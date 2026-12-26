# Phase 0.6A.1 重放手册

本仓库的隔离研究入口。依赖经过 0.6A 冻结并在本机复验的项目目录、.lab/h SDK/解释器、.lab/compute05、uv、CMake、Ninja、Linux x86_64、NVIDIA 580.196.07 和 CUDA Toolkit 12.8.1。全新机器须先恢复并核验这些前提。不要在用户的脏工作树导入或合并。所有下载和长编译须在批准范围内。以下约定从原项目根执行，实际实验用短名 physical061，.lab/physical06a1 为其本地别名。示例中的 lab 必须是新目录，不能复用已交付的输出根。

```bash
set -euo pipefail
R=$PWD
w=$R/.lab/physical061
c=$R
x=$c/experiments/physical06a1
p=$R/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
u=$R/.lab/p1/uv
# 已交付目录只读检查
git -C "$c" status --short
"$p" -B "$x/verify_source.py" "$c" custom "$w"
(cd "$c" && sha256sum --quiet -c reports/phase-0-6a-1/checksums.sha256)
```

上述只读检查针对合入后的研发分支。若本机没有已准备好的原生依赖缓存，省略 verify_source.py 的最后一个参数 `"$w"`即可只核对两个 Subtree。源码位置见 [Quadrants](../../third_party/quadrants/) 和 [Genesis World](../../third_party/genesis-world/)。历史 `.lab/physical061/candidate` 用于复核合并前的交付，查看源码不需要进入它。下文会为重放另设一套目录。

## 恢复与更新

从合入后的 Git 历史恢复原版和打补丁的完整 tree，不需要远端或个人源码缓存。另建空工作目录后执行以下步骤。开发重建时使用独立可写候选分支，新 pin 经人审，不改已冻结清单。lab 的 envs、jobs、home、manifests、builder、abi 都不得链接回旧环境。

```bash
w=$(mktemp -d "$R/.lab/replay061.XXXXXXXX")
git worktree add -b "review-$(basename "$w")" "$w/candidate" 30663d40421544fa5e55001f892226e2c14ec07b
c=$w/candidate; x=$c/experiments/physical06a1
mkdir "$w"/{home,manifests,regenerated,home-usd,previous-pins}
git rev-parse 1816ff6 >"$w/pristine"
git rev-parse 50d198e >"$w/qpatch"
git rev-parse c2fb93f >"$w/custom"
git worktree add --detach "$w/base-restore" "$(cat "$w/pristine")"
"$p" -B "$x/verify_source.py" "$w/base-restore" pristine
"$p" -B "$x/verify_source.py" "$c" custom
# 此处只归档新重放分支的旧预期，勿在已交付 worktree 执行
mv "$x"/locks/*.sha256 "$w/previous-pins/"
```

若要验证上游来源，先检查 URL、ls-remote、tag 解引用和路径变更，在独立目录执行。既有两个 squash 导入提交用 `git subtree add --prefix=third_party/组件 --squash 路径 filtered` 创建，勿对已有目录再 add。select_source.py 仅用于本次锁定的 tag；新版本须先无 blob 枚举、审批新增内容、审查 gitlinks 与许可，再更新过滤规则。保留 split 祖先关系。

```bash
mkdir "$w/audit"
for r in quadrants genesis-world; do
  v=v1.6.0; if [[ $r == genesis-world ]];then v=v1.7.0;fi
  git clone --no-checkout --single-branch --filter=blob:none --depth 1 --branch "$v" "https://github.com/Genesis-Embodied-AI/$r.git" "$w/$r"
  "$p" -B "$x/select_source.py" "$w/$r" "$r" "$w/audit"
  cmp "$w/audit/$r.json" "$x/locks/$r.json"
  git -C "$w/$r" fetch --depth=2 --filter=blob:none --no-tags origin "$(git -C "$w/$r" rev-parse HEAD)"
done
bash "$x/real-quadrants.sh" "$w" realqd
bash "$x/rehearse.sh" "$w" drill2
```

最后一条在模拟冲突时预期返回 42。检查真实冲突、补丁意图与两边各自 diff，不能把意外冲突自动标记通过。仅当冲突恰为本次已审选择保留的注释和只读诊断时，分别先 genesis-world 再 quadrants，人工确认后运行下列命令。第一次续跑在第二次冲突仍应返回 42。真实上游更新严禁用此演练专用处理器。

```bash
# r 按本次正在审查的组件设置
git -C "$w/drill2" diff --cc
sha256sum < "$w/drill2-$r.conflict" |cut -d' ' -f1 >"$w/drill2-$r.approved"
bash "$x/resume-review.sh" "$w" drill2 "$r"
# 两次结束后
git -C "$w/drill2" rev-parse HEAD >"$w/update"
git -C "$c" diff "$(cat "$w/custom")" "$(cat "$w/update")" -- third_party/{genesis-world,quadrants}
```

## 工具链、依赖与构建

toolchain.py 读取固定 deb 摘要、隔离解包并修正该副本里的 Z3 路径。可把已有的 11 个 deb、z3.deb 和 glsl.tar.xz 放入新目录离线重放。初次获取在 apt.llvm.org Jammy 校验 InRelease、Packages.gz 与下载对象，签名指纹 6084F3CF814B57C1CF12EFD515CF4D18AF4F7421。禁止系统安装。runtime_lock.py 校验旧 uv 缓存未打包文件的 RECORD 再重封装，74 个本地 ZIP 与另 16 个已有 wheel 均须与实验 runtime.lock 核对。ZIP 文件时间改变也会导致 SHA 改变，若不匹配必须重新审计和独立锁定，不要跳过哈希。builder 使用 12 个包，现场 11 个由 uv 缓存按版本离线安装，NumPy 用同版实测缓存重封装件。以下为按哈希重新准备 builder 的方式。

```bash
"$p" -B "$x/toolchain.py" "$w"
"$p" -B "$x/deps.py" "$w/deps"
"$p" -B "$x/verify_source.py" "$c" custom "$w"
"$p" -B "$x/runtime_lock.py" "$R" "$w/wheels" >"$w/runtime.lock"
cmp "$w/runtime.lock" "$x/locks/runtime.lock"
uvlab(){ env -i PATH=/usr/bin:/bin HOME="$w/home" UV_CACHE_DIR="$w/cache" UV_SYSTEM_CERTS=true UV_PYTHON_DOWNLOADS=never "$u" "$@"; }
uvlab venv --python "$p" "$w/builder"
uvlab pip install --python "$w/builder/bin/python" --no-deps --require-hashes -r "$x/locks/build.lock"
uvlab pip check --python "$w/builder/bin/python"
buildone(){
  /usr/bin/time -v -o "$w/$1.time" bash "$x/build.sh" "$R" "$w" "$(cat "$w/$2")" "$3" "$w/$1" >"$w/$1.log" 2>&1
  echo 0 >"$w/$1.rc"
}
buildone G0 pristine genesis-world
buildone Q0d pristine quadrants
buildone G1 custom genesis-world
buildone Q1 custom quadrants
"$p" -B "$x/source_identity.py" "$R" "$w" WHEEL_REF "$w/manifests/WHEEL_REF.json"
sha256sum < "$w/manifests/WHEEL_REF.json" |cut -d' ' -f1 >"$x/locks/WHEEL_REF.sha256"
bash "$x/pair.sh" "$R" "$w" SOURCE_PRISTINE Q0d G0
bash "$x/pair.sh" "$R" "$w" SOURCE_CUSTOM Q1 G1
```

A1Q0 即 Q0d，A1Q1 即 Q1。二者独立干净构建，Q0d 中断续建的实际日志另存。pair.sh 处理全新环境或已有 90 项普通依赖的空核心环境。务必先比对旧、新清单的源码与编译输入以及实际产物，再允许新实验加载。构建产物随版本并存，禁止以同名 wheel 覆盖上一次结果。

## 实验、重建与回退

```bash
bash "$x/usd.sh" experiments/physical06a/world.py make "$w/regenerated"
bash "$x/usd.sh" experiments/physical06a/world.py project "$w/regenerated"
for v in WHEEL_REF SOURCE_PRISTINE SOURCE_CUSTOM UPDATE ROLLBACK;do
  "$p" -B "$x/launch.py" "$R" "$w" "$v" prepare
done
"$p" -B "$x/matrix.py" "$R" "$w" screen
# 仅在原版 worker 有完整上游、设备及热缓存验证后
"$p" -B "$x/coexist.py" "$w/jobs/SOURCE_PRISTINE" 1 3 cpu
"$p" -B "$x/coexist.py" "$w/jobs/SOURCE_PRISTINE" 1 4 cuda
"$p" -B "$x/restart.py" "$R" "$w" SOURCE_PRISTINE 3
buildone G2 update genesis-world
bash "$x/incremental.sh" "$R" "$w" "$(cat "$w/update")" >"$w/Q2.log" 2>&1
bash "$x/pair.sh" "$R" "$w" UPDATE Q2 G2
# 所有编译及安装停止后，从清空的独立 HOME 开始。先归档预跑缓存
"$p" -B "$x/fresh.py" "$w" screen-cache
"$p" -B "$x/matrix.py" "$R" "$w" measure
bash "$x/consume.sh" "$w"
"$p" -B "$x/matrix.py" "$R" "$w" recovery UPDATE
bash "$x/install.sh" "$R" "$w" ROLLBACK
bash "$x/rollback.sh" "$R" "$w" "$w/base-restore"
"$p" -B "$x/negative.py" "$R" "$w" "$w/negative"
"$p" -B "$x/fresh.py" "$w" before-rollback SOURCE_PRISTINE
"$p" -B "$x/matrix.py" "$R" "$w" recovery ROLLBACK
bash environments/core.sh python -B -m pytest -q -p no:cacheprovider "$c/tests/test_physical06a1.py"
```

重放在不同根目录运行时，viewport.sh 只允许经过验证的本次定制 job。独立 SDK 由原项目根定位。既有项目的全量回归从原根运行 `bash experiments/compute05/recheck.sh`；其输出来自新的 recheck、studio 等工作目录。不要重复使用旧 job。失败后保留该目录及日志，用新目录重试。正式 compare 在新进程导入冻结的 validate、contract，按相同阈值检查。旧 Newton 的 nt4 仅用于历史记录，没有参与本期交接。

Q2 只用于冲突恢复，复用已经完整构建的 Q1 **临时导出**，对比 Git tree 后仅替换两个已审路径，产生新提交、重新编译、链接、打包并安装到 UPDATE。Q1 的 wheel、主工程 worktree、原证据和 pristine 均不动。若要完全隔离可另用 buildone Q2 update quadrants。回退用原版 wheel SHA 和 fresh venv。negative.py 会临时挪动 ROLLBACK 内单个文件，限定于本次独立拷贝，禁止指向其它环境。

## 复核

选用已通过的独立仿真和更新执行记录，继续执行以下验证。重建时平台、锁、旧缓存内容及裸机安装位置可能不同，新的来源摘要须独立审阅。

```bash
env -i PATH=/usr/bin:/bin HOME="$w/home" OPENBLAS_NUM_THREADS=1 "$w/envs/SOURCE_PRISTINE/bin/python" -Bs "$x/check_recovery.py" "$w"
bash "$x/usd.sh" "$x/reject_snapshot.py" "$w/jobs/SOURCE_CUSTOM"
"$p" -B "$x/repeat.py" "$R" "$w" cuda
"$p" -B "$x/camera_retest.py" "$R" "$w" isolated-camera
```

本次第一轮和正式相机触发了旧环境内 Numba 写缓存。修复版 launcher 和 worker 显式设置 NUMBA_CACHE_DIR 与 NUMBA_CACHE_LOCATOR_CLASSES，避免 UserProvidedCacheLocator 失败后落回源码目录。重放时建议以只读挂载的原始环境测试，不能把 -IB 当作文件系统权限控制。camera_retest.py 只比较复测前后，不能逆转首轮偏差。

原实验还使用原项目的绝对位置作为运行证据。归档中的工作区路径是测量结果，不能用于发现依赖。local-files.json 相对原主项目根解析；checksums.sha256 相对该版报告所在的仓库根解析。运行 collect.py 时传原项目根、新实验根和本次空报告根，预先创建 build-manifests、runtime-manifests、build-logs、comparison、negative-tests。不要在历史报告上直接调用收集器。
