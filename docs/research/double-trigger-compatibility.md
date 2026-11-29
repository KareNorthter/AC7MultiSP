# Double Trigger 合作模式兼容排查

本任务从 main `64a552f`（2.27.0）接续，先只读采集，再依作者“能否修复”授权完成源码候选。运行规则见[挂载设计](../engineering/multi-sp-mount-design.md#合作会话的首次弱身份修订源码候选)；本页仅维护现场、来源与验证边界。来源阶段未改配置、游戏或第三方 Mod，也未编译、安装或运行测试。fe9ccb1随后已由集成任务接收并成套构建为[2.27.1 beta1候选EXE](../../evidence/2.27.1-beta1-exe-delivery.json)，待作者实机验证；原始观察及采样边界保持。正式状态仍见[项目入口](../../README.md)。

## 2026-11-01：M15 加入方 F/A-18F

作者确认朋友开房、自己加入；机库多 SP 模型正常，任务中提示模型失败，兵装等功能继续正常。作者最初写 F/A-18E，核对日志后明确更正为 F/A-18F。本次实际方案为 QAAM＋LASM 两 SP（配置 `0,1,-1`），不能记作三种 SP 逐项通过。

现场为 PID 4912，AC7MultiSP 2.27.0；Double Trigger 日志头为 `0.4.0+eef8254b`、协议 56。联机日志确认加入方、任务 115／ms15、Ace 难度、本机机体编号 103、皮肤 8。机体与兵装对照依本次挂载记录及项目现有 F/A-18F 规格，不把 F/A-18E 的兵装或布局混入。

原始三份日志副本保存在 `E:/AC7_MultiSP/Temp/tasks/20261101-double-trigger-m15/`，文件为 `native.log`、`mod.log`、`ac7mp.log`。原始联机日志含个人标识，仅本机保存，不提交或上传。安装目录为 `E:/SteamLibrary/steamapps/common/ACE COMBAT 7/`；安装回执与运行会话均标识 2.27.0。

以下时间为北京时间（核心日志原始时间为 UTC）：

| 时间 | 直接证据 | 含义 |
|---|---|---|
| 20:31:28.432 | `FIXED_MOUNT_HOOKS_READY` | 本次六个模型钩子已完成安装；不是入口指纹拒绝 |
| 20:31:28.435 | `MOUNT_ASSET_READY MSP_f18f_lasm_inner` | 所需模型资源已登记 |
| 20:32:31.789 | ms15、AceGameMode，运行许可启用 | 不是多人门禁导致增强功能整体关闭 |
| 20:32:34.578 | `FIXED_MOUNT_BOUND aircraft=f18f kinds_mask=3 physical_positions=8 rack_mask=3` | 任务内曾完成双 SP 挂载绑定 |
| 20:32:34.588 | `NATIVE_DONE op=setup sp=[9,12]` | 本次兵装初始化完成 |
| 20:32:54.517 | `FIXED_MOUNT_ERROR CFA舱门：切换激活器失效` | 首次真实 SP 互切的模型准备阶段失败 |
| 20:32:54.520 | `NATIVE_DONE op=switch`，`SP_SWITCH_COST ok=true` | 外观失败未阻止此次兵装切换 |
| 20:32:56.477 起 | 后续 `SP_SWITCH_COST models=false ok=true` | 后续兵装继续工作，外观保持退让 |

## 已定位的源码路径

`initialize`（[weapon_bridge.cpp](../../src/weapon_bridge.cpp)）在原生兵装重建前调用 `fixedMountBeforeRebuild`（[su30sm_fixed_mount.hpp](../../src/su30sm_fixed_mount.hpp)），后者调用 [light_mount_animation.hpp](../../src/light_mount_animation.hpp) 的 `mountLightAnimationBeforeRebuild`。

该共用分支覆盖 CFA-44 及部分局部机构机体，包括 F/A-18F。本次错误来自 `mountAlive(fixedMount.animationActivator)` 检查；此前已核对本次请求激活器地址等于模型绑定所保存的地址。文案仍冠以“CFA舱门”，不能据此认定机体识别错成 CFA-44。

`mountAlive` 按对象表的地址、索引和序列号核对身份，失败后抛出上述错误。外层捕获进入 `fixedMountFail`，保存警告、归还挂载接管；兵装事务继续。因此本次现象更准确地描述为“任务挂载先绑定成功，首次 SP 互切时因身份检查失败停用”，不是开场资源一直没加载。

## M15 尚未确认的下层原因

日志未记录绑定时与失效时的对象表条目，不能区分真实销毁／换代、条目变化及序列号惰性分配。引擎的序列号可在尚未分配时为零，随后通过原生机制分配；本项目直接读取序列号保存身份，因此“零到非零使旧快照失配”是待验证假设，不能据此删除身份保护或写成 Double Trigger 已被证实修改该对象。

机制参考：[Epic GetSerialNumber](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/CoreUObject/FUObjectArray/GetSerialNumber)及[AllocateSerialNumber](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/CoreUObject/FUObjectArray/AllocateSerialNumber)。这两页为后续引擎版本接口说明，仅支持通用机制线索；本次 AC7 构建的具体变化必须以现场为准。

未取得 Double Trigger 0.4.0 源码；本机发现的旧 0.2.2 源码不能当作现行版本依据。此前快速任务入口兼容是另一已记录问题，见[快速任务正文](../engineering/quick-mission-launch.md#double-trigger已安装时的单人快速任务兼容源码候选)，不能替代本次归因。

## 2026-11-01：EX02 加入方普通 Su-57 只读现场

作者通知已出击“s57”并授权观察。当前 PID 11072，任务为 EX02／SP Mission 2（编号 2102）、Hard 难度，实际玩家类 `AcePlayerPawn_pkfa_s05_C`，不是 Su-57 TGM。Double Trigger 仍为 `0.4.0+eef8254b`，本 Mod 为正式 2.27.0。已按对应正式构建的摘要核对当前安装核心；私有诊断 DLL、交付 DLL 和安装 DLL 的 `.text` 完全一致且映像基址相同，故使用该构建保留符号定位数据，不猜其他构建的全局变量 RVA。

日志显示三 SP 配置 `0,1,2`、初始库存 `44,28,650`，分别对应 4AAM／GPB／PLSL，与 [Wiki 的 AC7 原机说明](https://acecombat.wiki.gg/wiki/Su-57)及现有配置规格相符。本轮未读取画面上的选装、HUD、F6 三处文字，不宣称显示名称核查通过。

| 北京时间 | 证据与边界 |
|---|---|
| 21:07:45.165 | `FIXED_MOUNT_BOUND aircraft=pkfa kinds_mask=7 physical_positions=5 rack_mask=5`，任务模型曾绑定成功 |
| 21:07:45.176 | 三 SP 初始化成功；共用舱门 `AIRCRAFT_BAY_BOUND mode=shared01_close` |
| 21:07:48.140 | `FIXED_MOUNT_ERROR 内舱：姿态发布校验失败，已退回原生外观` |
| 21:07:48.181 | 共用舱门另报 `COMPATIBILITY_FALLBACK capability=bay_animation stage=parts_update`，原因是玩家会话或资源实例失效 |
| 21:07:51.627 | 日志中的第一次真实 SP 互切晚于两处失败；不能把本次退让归因于切换操作 |
| 21:08:35、21:11:07 | 两次只读快照确认当前玩家与激活器有效，记录当前身份及首次舱门故障上下文 |

直接观察到：共用舱门**首次故障账本**保存的激活器序列号为 **0**，当前同地址、同 UObject 索引 **49447** 的激活器序列号为 **34381**，对象名仍为 `PlayerWeaponActivator`，Outer 仍指向本次真实玩家；当前玩家及世界与故障上下文的地址、索引、序列号一致。当前激活器没有 PendingKill／Unreachable 标志。`CompatibilityFailures` 保留首次上下文，后续兵装切换不会刷新成新序列号，因此这不是把当前值误当作故障前值。

上述结果直接证实“保存为零的激活器身份与后来正序列号失配”，有力支持惰性分配导致误判的解释；仅凭零序列号仍不能绝对排除同地址、同索引发生过复用，不能把身份失配简单等同于对象销毁，或宣称已证明由 Double Trigger 哪个函数分配。任务模型自己的 `mountLocalBeforePublish` 捕获所有异常后只设置姿态故障标记，原始异常信息没有保留；模型清理还会清空旧绑定。因此**共用舱门身份失配已取得直接证据；模型回调是否同因仍是高相关候选**，不冒充已定位到回调内某一个 require。F/A-18F 的首次切换错误仍只有日志证据，未取得其故障前身份。

对应符号为 `aircraftBayFailures` 的 RVA `0x23d2f0`；首条 `CompatibilityFault.context.activator` 位于其后 16 字节。此结构由 [compatibility_lifecycle.hpp](../../src/compatibility_lifecycle.hpp)声明。当前 [aircraft_bay_animation.hpp](../../src/aircraft_bay_animation.hpp)的 `aircraftBayCurrent`使用严格身份比较；模型路径则在 [local_mount.hpp](../../src/local_mount.hpp)的 `mountLocalBeforePublish`／`mountLocalMaintain`中退让。修复应研究首次绑定取得稳定原生弱身份，不得把零序列号改成任意身份通配、只比较指针或清掉故障后强行重试。

原始现场和只读采集器保存在 `E:/AC7_MultiSP/Temp/tasks/20261101-double-trigger-m15/11072/`及其上级，均为忽略文件；精简摘要见[观察记录](../../evidence/double-trigger-ex02-su57-observation-20261101.json)。首份快照名含 `before-switch` 只是采集计划标签，实际时间已晚于模型失败及多次切换，**不能作为故障前快照**。未调用游戏函数、写入进程、切换武器、重置故障或改配置；后续飞行／切换均为作者操作。本轮没有新增运行源码或修复产物。

## 继续条件

作者随后授权修复；补充反馈当前任务关闭再开启模型后虽不报错，但仅PLSL吊舱显示，弹舱动画及SP导弹模型异常。该反馈不能算模型恢复成功，也不能用切换开关清除故障来作为修复。对应候选按挂载正文维护首次稳定身份、独立故障账本及原始姿态异常诊断；没有修改原有PAK、布局或动画资源。

作者后续停在主菜单并授权核对原生入口，实际仍为PID11072。此前依据命令未显示进程而称“游戏已退出”的推断不准确，后续以明确进程路径/PID及采样为准。只读采集确认原生赋值入口`0xbd9030`调用`0xbda870`；后者在序列号0时执行引擎全局计数器`lock xadd`及条目`lock cmpxchg`，已经分配则返回既有值。原生取回`0xbe2ee0`核对序列号和PendingKill/Unreachable；赋值59、分配151、取回108字节的完整实现均已采样。未在进程中调用这些函数。

先前从当前Double Trigger安装件的地址校验表独立找到两处入口，32字节CRC与本次解密采样吻合；现用UE4SS弱引用赋值只复制条目现有序列号，因此不作为分配接口。这些来源及原始采样摘要见[原生接口核对](../../evidence/native-weak-entry-source-20261101.json)，原件留`E:/AC7_MultiSP/Temp/tasks/20261101-double-trigger-m15/native-weak-functions-11072.json`与`native-weak-allocator-11072.json`。源码最终采用三处完整字节核对，不采用CRC32放行未知实现。

本轮源码候选针对已观察的零序列号保存问题；不能追认Su-57原先被吞掉的姿态异常必定只有这一个原因。后续需成套构建后由作者验证首次出击与持续显示、SP互切、模型开关的明确拒绝、新实例恢复，以及无Double Trigger环境。普通Su-57与F/A-18F各走不同分支，不能以单架通过推导全部兼容。该来源阶段未交付安装包，后续候选构建见页首记录；尚无实机验收结论。
