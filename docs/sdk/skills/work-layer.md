# 草案 · 编辑层

新任务 create_fixture 后 inspect 记录 revision 和原层哈希。确认 GUI 没有未保存的修改，向指定 Tile 发送一次带旧 revision 的绝对平移。重新 inspect 并检查新位置和原哈希，通知 GUI 显式 Reload。冲突或 FOREIGN_EDIT 时停止，保留现场，禁止强制重写。需撤回已提交移动时先核对最新 revision，再发一笔回到原坐标的操作。详见 [示例](../API_REFERENCE.md)。
