#!/bin/bash
# ev.sh port  (JS dari stdin)
curl -s -m ${T:-250} --data-binary @- http://127.0.0.1:$1/eval; echo
