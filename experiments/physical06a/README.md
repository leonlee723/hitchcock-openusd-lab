# 重放 0.6A

从仓库根运行 Bash。精确的已跑命令、退出值见 [gates](../../reports/phase-0-6a/gates)，行首依次为名称、退出值，余下为命令。对应同名 .log、.time 和 world/。下文用变量替换本次绝对路径，按功能归组。旧错误与修复版本分开，以最终代码重跑不会复现已修复的拼写错误。

## 前置与隔离

本机已具备 phase-0.5 原生 SDK、.lab/compute05/install、.lab/h/sdk、发行 stage、受管 Python/uv、编译工具、NVIDIA 驱动、系统 CUDA 12.8.1、EGL 和真实 X 会话。缺任一项应记录对应 BLOCKED。准备约 20 GiB 以上空间及 JIT 余量。不得升级系统或强行装入正式 Python。无新资产、模型或许可接受。本轮批准的下载限隔离依赖。新机器缺少大轮子时先确认授权。

```bash
source experiments/physical06a/env.sh
mkdir -p "$w/home"
d=$(mktemp -d "$w/world.XXXXXXXX")
# 仅空环境执行。已有环境直接检查，不要覆盖。
clean "$u" venv --python "$q" "$w/gen"
clean "$u" venv --python "$q" "$w/nw"
clean "$u" pip install --python "$g" --require-hashes -r "$x/gen.lock"
clean "$u" pip install --python "$g" --require-hashes -r "$x/extra.lock"
# 本机复用用户 uv 存档，逐 RECORD 验证并重封装。仅新建空 wheels 目录。
cp "$x/repack.py" "$w/"
"$p" -B "$x/torchdeps.py" > "$w/torch.list"
"$p" -B "$w/repack.py"
clean "$u" pip install --offline --no-deps --link-mode hardlink --python "$g" "$w"/wheels/*.whl
clean "$u" pip check --python "$g"
curl -fLsS --max-time 240 --retry 1 https://github.com/NVIDIA/warp/releases/download/v1.20.1/warp_lang-1.20.1%2Bcu12-py3-none-manylinux_2_28_x86_64.whl -o "$w/warp_lang-1.20.1+cu12-py3-none-manylinux_2_28_x86_64.whl"
clean "$u" pip install --python "$n" --find-links "$w" --require-hashes -r "$x/newton.lock"
```

本次另在 new 环境编译安装过 new.lock 以检查默认 Warp，未用它出仿真结果。最终 nw 安装使用上述命令加 --offline（缓存已齐）。gen、extra、new 锁由 clean "$u" pip compile 输入.in --python 对应解释器 --generate-hashes -o 输出.lock 产生。newton.lock 改用官方 cu12 发布摘要。gen.lock 是安装中间态，nvrtc 与 nvjitlink 12.9.86 在安装缓存 Torch 时被 12.8.93 替换。torch.lock 列出原版 Linux 轮子的精确版本和官方摘要，Torch 来自 download.pytorch.org/whl/cu128，其他来自 PyPI。缓存重封装包字节不等同于原版，不能套用原版 ZIP 哈希。若无缓存，经授权可改从上述仓库按 torch.lock 安装原版轮子，此路径未在空机器演练。不要把三个锁同时交给解析器。

## 求解和数值

以下使用新目录。对已有 world 不要执行写入步骤。env.sh 的 gate 会拒绝已存在的日志名，sim 使用固定日志名；重跑先把日志根改到新目录，原解释器与脚本绝对路径保持不变。

```bash
source experiments/physical06a/env.sh
d=$(mktemp -d "$w/world.XXXXXXXX")
w=$d/logs
mkdir "$w"
nv=/usr/local/cuda-12.8
env -i PATH="$nv/bin:/usr/bin:/bin" "$nv/bin/nvcc" -arch=sm_86 -cudart shared -O2 "$x/smoke.cu" -o "$d/smoke"
env -i LD_LIBRARY_PATH="$nv/lib64" "$d/smoke"
bash "$x/run.sh" gen cuda_check.py
bash "$x/usd.sh" "$x/world.py" make "$d"
bash "$x/usd.sh" "$x/world.py" project "$d"
g++ -std=c++17 -O3 -fPIC -shared "$x/kernel.cpp" -o "$d/kernel.so"
"$p" -B "$x/measure.py" "$d" "$d/measured"
for actor in nw gen; do
  for scene in A B; do bash "$x/run.sh" "$actor" importer.py "$d" "$actor" "$scene"; done
  pre=nt
  if [[ $actor == gen ]]; then pre=gs; fi
  sim "${pre}1" "$actor" cpu A 240
  sim "${pre}2" "$actor" cpu B 240
  sim "${pre}3" "$actor" cpu A 480
  sim "${pre}4" "$actor" cuda A 240
  sim "${pre}5" "$actor" cuda B 240
  "$n" -B "$x/validate.py" "$d/$pre"{1,2}
  "$n" -B "$x/validate.py" "$d/${pre}3"
  "$n" -B "$x/validate.py" "$d/$pre"{4,5}
done
"$n" -B "$x/exec_input.py" "$d"
for dev in cpu cuda; do
  for mode in warm cold; do bash "$x/run.sh" gen bridge.py "$d" "$dev" "$mode"; done
done
env -i HOME="$PWD/.lab/physical06a/home" PATH=/usr/bin:/bin bash "$x/label.sh" "$d"
sim ga0 gen cpu A 240 plain0
for i in 0 2 3; do sim "ge$i" gen cpu A 240 "width$i"; done
"$n" -B "$x/validate.py" "$d"/{ga0,ge0}
"$n" -B "$x/validate.py" "$d"/{ge2,ge3}
sim replay nw cpu A 240
sim coast nw cpu A 240 coast
"$n" -B "$x/control.py" "$d"
bash "$x/run.sh" nw advanced.py "$d" cloth free
bash "$x/run.sh" nw advanced.py "$d" softstiffdrag
bash "$x/run.sh" nw bounded.py "$d"
bash "$x/run.sh" gen camera.py "$d"
```

已知负例单独执行 advanced.py "$d" soft、advanced.py "$d" softdrag 和 hinge.py "$d"（均以前缀 bash "$x/run.sh" nw 调用）。deform.initial、deform.second 保存在本机，第一次 240 Hz、第二次 960 Hz。首次尝试和最终版本的错误见报告。

## 重开、界面与回归

```bash
"$n" -B "$x/pack.py" "$d" nt4
"$n" -B "$x/audit.py" "$d"
bash "$x/usd.sh" "$x/bake.py" "$d"
bash "$x/check.sh" "$d"
bash "$x/usd.sh" "$x/verify_usd.py" "$d"
for actor in gen nw; do bash "$x/run.sh" "$actor" verify_usd.py "$d"; done
bash "$x/viewport.sh" "$d"
bash "$x/live.sh" "$d" live1
for i in 1 2 3; do "$p" -B "$x/coexist.py" "$d" 0 "$i" cpu; done
"$p" -B "$x/coexist.py" "$d" 1 4 cpu
"$p" -B "$x/coexist.py" "$d" 1 5 cuda
timeout -k 3 8 bash "$x/run.sh" gen kernels.py "$d" quad cuda load   # 预期 124
"$p" -B "$x/faults.py" "$d"
sim recover nw cpu A 240
"$n" -B "$x/validate.py" "$d"/{nt1,recover}
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider tests/test_physical06a.py
bash experiments/compute05/recheck.sh
"$p" -B "$x/verify.py"
sha256sum -c reports/phase-0-6a/checksums.sha256
```

本次 live1 的 gate 记录在原根，重放时 live.sh 使用任务内 logs。metrics.py 读取本次的同级 nt.gpu、gs.gpu（nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu --format=csv -lms 300），以及各 GUI run 记录。复查原始结果可直接设 d=$PWD/.lab/physical06a/world.BTGVLpa2 并运行只读 verify_usd.py、audit.py、metrics.py。只携带交付目录时将 reports/phase-0-6a/world 复制到一个空父目录下的 world.BTGVLpa2，保留项目名以通过 verify_usd.py。原始完整轨迹、JIT 映射和回归日志按 local-files.json 定位。
