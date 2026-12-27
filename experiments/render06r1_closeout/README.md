# Closeout 离线复核

从原仓根运行。另一已合并检出可把 X 设为其同名目录的绝对路径。原实验根仅作证据与运行时，禁止写入。先核验冻结清单。Python 禁止 -O。设备实验限同机、单卡串行、已授权 OptiX，禁止其他重载任务，预留桌面 2 GiB。新目录不覆盖历史。

```bash
set -e
X=$PWD/experiments/render06r1_closeout
W=$PWD/.lab/phase06r1.shVCGEgq
P=$W/envs/SOURCE_PRISTINE/bin/python
Z=$(mktemp -d "$PWD/.lab/phase06r1-closeout.XXXXXXXX")
export TMPDIR="$Z" PYTHONDONTWRITEBYTECODE=1
"$P" -B "$X/../render06r1/check.py"
"$P" -B "$X/verify_registry.py"
.venv/bin/python -B -m pytest -q -p no:cacheprovider "$X/test_closeout.py"
PHASE_JOB="$W/second" .venv/bin/python -B -m pytest -q -p no:cacheprovider "$X/../render06r1/test_contract.py"
"$P" -B "$X/evidence.py" > "$Z/review.json"
"$P" -B "$X/smoke.py" "$Z/smoke" > "$Z/device.json"
```

验收范围限固定输入。原生缺陷必须仍可观察。新 smoke 复用 second ELF 与内核，独占进程组和缓存，结果对比冻结帧。每次必须使用新输出目录。原 120 GiB 全流程要求不变。
