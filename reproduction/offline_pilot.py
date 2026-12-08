"""Launch the single authorized pilot with outbound sockets forbidden."""
import runpy
import socket
import sys
from pathlib import Path


def deny_network(*args, **kwargs):
    raise RuntimeError('Outbound networking is disabled for this cached pilot')


socket.socket.connect = deny_network
socket.socket.connect_ex = deny_network
socket.create_connection = deny_network
if len(sys.argv) != 2:
    raise SystemExit('Usage: offline_pilot.py NEW_OUTPUT_DIRECTORY')
sys.argv = ['run.py', 'pilot', '--seed', '20261205', '--output', sys.argv[1],
            '--subset-manifest', str(Path(__file__).resolve().parents[1]/'evidence/pilot/subset.json')]
runpy.run_path(str(Path(__file__).with_name('run.py')), run_name='__main__')
