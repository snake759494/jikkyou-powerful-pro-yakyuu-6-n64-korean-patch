# states.sh 롬 : 시험용 저장 상태를 한꺼번에(메뉴 m0, 시합 g0, 석세스 k5)
export PYTHONUTF8=1 ROM=$1
python tools/menu0.py & python tools/boot.py $1 out/g0.st &
(python tools/toname.py; python tools/typ.py k_suc.st kn.png "ㅎㅗㅇ>ㄱㅣㄹ" k4.st >/dev/null; python tools/play.py k4.st k5.st kd 5 "start:60" end; python tools/week.py k5.st wd.st 300) &
wait
