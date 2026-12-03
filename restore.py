#!/usr/bin/env python3
"""Offline full sunnypilot/HG 0x248 recovery. See README_AR.md before installation."""
import argparse
import base64
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

PACKAGE = Path(__file__).resolve().parent
BUILD = 'HG-LATERAL-BETA-0.3.11'
ROOT = Path('/data/openpilot')
STATE = Path('/data/azera-hg-recovery-state')
BETA_STATE = Path('/data/azera-hg-beta-state')
STAGE = Path('/data/hg-248-recovery-stage/openpilot')

def require(ok, message):
  if not ok:
    raise RuntimeError(message)

def digest(path):
  h = hashlib.sha256()
  with Path(path).open('rb') as f:
    for block in iter(lambda: f.read(1024*1024), b''):
      h.update(block)
  return h.hexdigest()

def atomic(path, data):
  path = Path(path)
  path.parent.mkdir(parents=True, exist_ok=True)
  fd, tmp = tempfile.mkstemp(prefix=path.name+'.', dir=path.parent)
  try:
    with os.fdopen(fd,'wb') as f:
      f.write(data); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,path)
    dfd=os.open(path.parent,os.O_RDONLY)
    try: os.fsync(dfd)
    finally: os.close(dfd)
  finally:
    if os.path.exists(tmp): os.unlink(tmp)

def save(path, value):
  atomic(path,(json.dumps(value,indent=2,sort_keys=True)+'\n').encode())

def run(command, **kwargs):
  return subprocess.run(command, check=True, **kwargs)

def manifest():
  return json.loads((PACKAGE/'manifest.json').read_text())

def safe(root, rel):
  rel=Path(rel)
  require(not rel.is_absolute() and '..' not in rel.parts, 'Unsafe package path')
  p=root/rel
  require(not p.is_symlink() and p.resolve().is_relative_to(root.resolve()), 'Unexpected file link: '+str(rel))
  return p

def verify_package():
  m=manifest()
  for row in (PACKAGE/'SHA256SUMS').read_text().splitlines():
    expected,rel=row.split('  ',1)
    p=safe(PACKAGE,rel)
    require(p.is_file() and digest(p)==expected,'Package file changed/missing: '+rel)
  for e in m['files']:
    require(digest(safe(PACKAGE/'payload',e['path']))==e['after_sha256'],'Payload mismatch: '+e['path'])
  require(digest(PACKAGE/m['base_bundle']['path'])==m['base_bundle']['sha256'],'Base bundle mismatch')
  sys.path.insert(0,str(PACKAGE/'tools'))
  from verify import verify_firmware
  verify_firmware(PACKAGE/'payload/panda/board/obj/panda.bin.signed',m['firmware'])
  print('PACKAGE_OK: complete pinned base, 29 cumulative files, F4 signature and all archive hashes.',flush=True)
  return m

def verify_checkout(root, m):
  require(root.is_dir() and not root.is_symlink(),'Expected an ordinary checkout directory')
  head=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
  require(head==m['base_commit'],'Wrong staged base commit')
  for e in m['files']:
    p=safe(root,e['path'])
    require(p.is_file() and digest(p)==e['after_sha256'],'Installed payload mismatch: '+e['path'])
  for rel,expected in m['dependency_guards'].items():
    p=safe(root,rel)
    require(p.is_file() and digest(p)==expected,'Dependency mismatch: '+rel)
  expected_changed={e['path'] for e in m['files'] if e['before_sha256'] is not None}
  changed=set(subprocess.check_output(['git','-C',str(root),'diff','--name-only','HEAD'],text=True).splitlines())
  require(changed==expected_changed,'Unexpected tracked changes in staged checkout: '+str(sorted(changed^expected_changed)))
  schema=root/'cereal/car.capnp'
  require(schema.is_symlink() and schema.resolve()==(root/'opendbc_repo/opendbc/car/car.capnp').resolve(),'Wrong cereal schema link')

def stage(destination, m):
  require(not destination.is_symlink(),'Stage must not be a symbolic link')
  destination=destination.resolve()
  require(destination.name=='openpilot','Stage path must end in /openpilot')
  require(destination!=ROOT and not destination.is_relative_to(ROOT),'Stage must be separate from /data/openpilot')
  require(not destination.is_symlink(),'Stage must not be a symbolic link')
  marker=destination.parent/'hg-stage.json'
  if destination.exists():
    require(marker.is_file(),'Stage already exists without a matching record; choose an empty directory')
    saved=json.loads(marker.read_text())
    require(saved.get('base_commit')==m['base_commit'] and saved.get('build_id')==BUILD,'Stage identity mismatch')
    verify_checkout(destination,m)
    print('STAGE_ALREADY_READY:',destination)
    return
  destination.parent.mkdir(parents=True,exist_ok=True)
  require(shutil.disk_usage(destination.parent).free>1600*1024*1024,'At least 1.6 GiB free space is required for staging')
  run(['git','clone','--no-hardlinks',str(PACKAGE/m['base_bundle']['path']),str(destination)])
  run(['git','-C',str(destination),'checkout','-B','staging-tici',m['base_commit']])
  run(['git','-C',str(destination),'remote','set-url','origin','https://github.com/sunnypilot/sunnypilot.git'])
  run(['git','-C',str(destination),'fsck','--full'],stdout=subprocess.DEVNULL)
  for e in m['files']:
    target=safe(destination,e['path'])
    if e['before_sha256'] is None:
      require(not target.exists(),'Unexpected new-file collision: '+e['path'])
    else:
      require(target.is_file() and digest(target)==e['before_sha256'],'Bundled base differs: '+e['path'])
    atomic(target,(PACKAGE/'payload'/e['path']).read_bytes())
    target.chmod(e['mode'])
  verify_checkout(destination,m)
  save(marker,{'build_id':BUILD,'base_commit':m['base_commit'],'runtime_files':len(m['files'])})
  print('STAGE_READY:',destination,flush=True)

def device_platform(m):
  require(Path('/AGNOS').exists(),'Installation actions run on the comma, not a desktop')
  require(Path('/VERSION').read_text().strip()==m['agnos_version'],
          'This frozen release requires AGNOS '+m['agnos_version']+'. OS images are not in this archive; no OS downgrade was attempted.')
  model=Path('/sys/firmware/devicetree/base/model').read_bytes().rstrip(b'\0').decode()
  require(model=='comma tici','Only original comma three (tici/DOS/F4) is supported')
  require(not os.environ.get('TMUX'),'Run from a separate SSH shell, outside the comma tmux session')

def device_command(action, root=ROOT):
  run([sys.executable,str(PACKAGE/'device_guard.py'),'--root',str(root),'--action',action])

def ancestor_pids():
  result={os.getpid()};pid=os.getppid()
  while pid>1 and pid not in result:
    result.add(pid)
    try:
      info=Path('/proc',str(pid),'status').read_text().splitlines()
      pid=int(next(x.split()[1] for x in info if x.startswith('PPid:')))
    except (OSError,StopIteration,ValueError): break
  return result

def checkout_processes(roots):
  ignored=ancestor_pids();found=[]
  for p in Path('/proc').iterdir():
    if not p.name.isdecimal() or int(p.name) in ignored: continue
    try:
      cwd=(p/'cwd').resolve(strict=True)
      cmd=(p/'cmdline').read_bytes().split(b'\0')[0].decode(errors='replace')
      if Path(cmd).name in ('bash','sh','zsh','sshd','tmux'): continue
      if any(cwd.is_relative_to(r.resolve()) for r in roots): found.append(int(p.name))
    except (OSError,ProcessLookupError): continue
  return found

def stop_runtime(root):
  panes=subprocess.run(['tmux','list-panes','-a','-F','#{session_name}\t#{pane_current_path}'],text=True,capture_output=True)
  sessions=set()
  for line in panes.stdout.splitlines():
    name,sep,cwd=line.partition('\t')
    if sep and Path(cwd).is_relative_to(root): sessions.add(name)
  require(sessions,'Could not identify the existing openpilot tmux session; no checkout was replaced')
  # All health checks ran before stopping the launcher; no forced safety mode.
  for session in sessions:
    run(['tmux','kill-session','-t','='+session])
  for sig in (signal.SIGINT,signal.SIGTERM):
    for pid in checkout_processes([root]):
      try: os.kill(pid,sig)
      except ProcessLookupError: pass
    end=time.monotonic()+3
    while checkout_processes([root]) and time.monotonic()<end: time.sleep(.1)
  require(not checkout_processes([root]),'Runtime processes remain; no directory swap was performed. Reboot and retry.')

def swap(root, staged, backup, journal_path, journal):
  require(root.is_dir() and not root.is_symlink(),'Current /data/openpilot must be an ordinary directory')
  require(not backup.exists(),'Backup path already exists')
  require(root.stat().st_dev==staged.stat().st_dev==backup.parent.stat().st_dev,'Stage/backup/root must be on the same filesystem')
  journal.update(phase='swapping',root=str(root),stage=str(staged),backup=str(backup))
  save(journal_path,journal)
  root.rename(backup)
  try:
    staged.rename(root)
  except BaseException:
    backup.rename(root)
    raise
  journal['phase']='swapped'
  save(journal_path,journal)

def install(staged, m):
  device_platform(m)
  require(ROOT.is_dir() and not ROOT.is_symlink(),'Boot an initial comma installation and enable SSH first; see README_AR.md')
  require(not PACKAGE.is_relative_to(ROOT),'Extract this recovery archive under /data, outside /data/openpilot')
  verify_checkout(staged,m)
  old_journal=STATE/'journal.json'
  if old_journal.exists():
    old=json.loads(old_journal.read_text())
    require(old.get('phase') in ('rolled_back','aborted'),'Existing recovery transaction; use --status, --recover or --rollback')
  device_command('install')
  stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S_%fZ')
  backup=Path('/data')/('hg-248-previous-'+stamp)
  beta_backup=STATE/('previous-beta-state-'+stamp)
  journal={'phase':'preparing','build_id':BUILD,'root':str(ROOT),'stage':str(staged),'backup':str(backup),
           'beta_backup':str(beta_backup),'had_beta_state':BETA_STATE.exists()}
  save(old_journal,journal)
  device_command('hold-updates')
  stop_runtime(ROOT)
  # These markers can activate an already-downloaded update on reboot.
  for index,marker in enumerate((ROOT/'.overlay_init',Path('/data/safe_staging/finalized/.overlay_consistent'))):
    if marker.exists():
      require(marker.is_file() and not marker.is_symlink(),'Unexpected updater marker')
      marker.rename(STATE/('blocked-marker-'+stamp+'-'+str(index)))
  if BETA_STATE.exists(): BETA_STATE.rename(beta_backup)
  BETA_STATE.mkdir(parents=True,exist_ok=True)
  save(BETA_STATE/'selection.json',{'build_id':BUILD,'enabled':False})
  try:
    swap(ROOT,staged,backup,old_journal,journal)
    save(BETA_STATE/'state.json',{'status':'installed','root':str(ROOT),'backup':str(backup),
      'files':m['files'],'base_commit':m['base_commit'],'package_version':'0.3.11',
      'installer':'full-recovery-r1','restore_with':'restore.py --rollback'})
    verify_checkout(ROOT,m)
    journal['phase']='installed';save(old_journal,journal)
  except BaseException:
    recover_files(old_journal)
    raise
  print('INSTALLED: full v0.3.11; READ_ONLY selected; existing installation preserved at '+str(backup))
  print('Run sudo reboot. After startup, --enable selects the beta for the following reboot.')

def recover_files(journal_path):
  j=json.loads(journal_path.read_text());root=Path(j['root']);backup=Path(j['backup'])
  require(j['phase'] in ('preparing','swapping','swapped','rolling_back'),'No interrupted transaction to recover')
  require(not checkout_processes([root,backup]),'Stop the comma runtime before file recovery; no files were changed')
  if backup.exists():
    if root.exists():
      saved=STATE/('interrupted-new-tree-'+str(time.time_ns()))
      root.rename(saved)
    backup.rename(root)
  require(root.is_dir(),'Both active checkout and its backup are absent')
  prior=Path(j['beta_backup'])
  if prior.exists():
    if BETA_STATE.exists(): BETA_STATE.rename(STATE/('interrupted-new-beta-state-'+str(time.time_ns())))
    prior.rename(BETA_STATE)
  elif not j['had_beta_state'] and BETA_STATE.exists():
    BETA_STATE.rename(STATE/('interrupted-new-beta-state-'+str(time.time_ns())))
  # A restored HG installation always starts unselected after recovery.
  selection=BETA_STATE/'selection.json'
  if selection.exists():
    value=json.loads(selection.read_text());value['enabled']=False;save(selection,value)
  j['phase']='rolled_back';save(journal_path,j)
  print('RECOVERED previous checkout. Updates remain paused. Reboot while parked.')

def rollback(m):
  device_platform(m)
  j=json.loads((STATE/'journal.json').read_text())
  require(j['phase']=='installed','No completed recovery installation to roll back')
  backup=Path(j['backup'])
  require(backup.is_dir() and not backup.is_symlink(),'Previous checkout is missing')
  device_command('rollback')
  stop_runtime(ROOT)
  j['phase']='rolling_back';save(STATE/'journal.json',j)
  recover_files(STATE/'journal.json')

def main():
  p=argparse.ArgumentParser(description=__doc__)
  group=p.add_mutually_exclusive_group(required=True)
  for n in ('verify-package','stage','install','enable','disable','check-buses','status','rollback','recover'):
    group.add_argument('--'+n,action='store_true')
  p.add_argument('--stage-dir',type=Path,default=STAGE)
  p.add_argument('--seconds',type=int,default=8,choices=range(3,61))
  a=p.parse_args();m=manifest()
  if a.status:
    for f in (STATE/'journal.json',BETA_STATE/'selection.json'):
      print(str(f)+':');print(f.read_text() if f.exists() else 'not present')
    return
  if a.verify_package: verify_package();return
  if a.stage:
    m=verify_package();stage(a.stage_dir,m);return
  device_platform(m)
  STATE.mkdir(parents=True,exist_ok=True)
  with (STATE/'recovery.lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if a.install:
      m=verify_package();stage(a.stage_dir,m);install(a.stage_dir.resolve(),m)
    elif a.recover: recover_files(STATE/'journal.json')
    elif a.rollback: rollback(m)
    elif a.enable or a.disable:
      verify_checkout(ROOT,m)
      device_command('enable' if a.enable else 'rollback')
      save(BETA_STATE/'selection.json',{'build_id':BUILD,'enabled':bool(a.enable)})
      print(('BETA' if a.enable else 'READ_ONLY')+'_SELECTED for next boot. Run sudo reboot while parked.')
      print('No CAN was sent. A later physical LKAS press and genuine healthy MDPS feedback remain required.')
    elif a.check_buses:
      verify_checkout(ROOT,m)
      device_command('signature')
      run([sys.executable,str(PACKAGE/'check_runtime.py'),'--seconds',str(a.seconds)])

if __name__=='__main__':
  try: main()
  except (RuntimeError,OSError,ValueError,subprocess.SubprocessError,AssertionError) as e:
    print('ERROR:',e,file=sys.stderr);sys.exit(1)
