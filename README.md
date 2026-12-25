# Task 3: Server Configuration as Code

## Ten checks

From section 1 of BASELINE.md, I checked these ten things on api-01, api-02 and web-01:

1. openssh-server version is 1:8.9p1-3ubuntu0.11
2. openssl version is 3.0.2-0ubuntu1.19
3. telnetd is not installed
4. rsh-server is not installed
5. ssh service is running
6. chrony service is running
7. PermitRootLogin is no
8. PasswordAuthentication is no
9. MaxAuthTries is 3
10. X11Forwarding is no

## Script and result

The script is `check_drift.py`. It reads `packages.txt`, `services.txt` and `sshd_config` from each server snapshot and prints OK or DIFFERENT for each check. The full output is in `result.txt`.

## Differences

| Server | Check | Expected | Actual | Decision |
| --- | --- | --- | --- | --- |
| api-01 | MaxAuthTries | 3 | 6 | must be repaired |
| api-01 | X11Forwarding | no | yes | must be repaired |

api-02 and web-01 passed all ten checks. I checked OPS-NOTES.md and there is no approved change for these two differences on api-01, so neither difference is allowed. The full list is in `drift_register.csv`.

## Repair

The repair for both differences is in `repair.yml`. It is an Ansible playbook that sets MaxAuthTries to 3 and X11Forwarding to no in /etc/ssh/sshd_config, then restarts ssh. I did not run it on a real server.

## Explanation

The most dangerous difference is MaxAuthTries 6 on api-01, because it gives an attacker twice as many login attempts in each connection as the baseline allows. X11Forwarding yes is also a risk, because it opens an extra feature on a production API server that does not need a graphical display. A script is better than checking by hand because it checks every server in exactly the same way. It does not get tired, skip a line, or read the wrong value. It also finishes in seconds, so the same check can be repeated after every change. The saved result gives clear evidence of what was different and when it was found. This makes drift easy to repair before a small difference becomes a security problem.
