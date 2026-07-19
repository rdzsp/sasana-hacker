#!/bin/sh
set -e

# sshd without -D daemonizes itself (forks to the background) on its own,
# so this just needs to be kicked off once before Apache becomes this
# container's foreground (PID 1) process below.
/usr/sbin/sshd

exec apache2-foreground
