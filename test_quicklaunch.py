import sys
from PyQt5.QtWidgets import QApplication, QPushButton

sys.path.insert(0, r'C:\Users\Dragon\Desktop\Examples\taiji-pet')

try:
    from taiji import QuickLaunchButton
    
    print("QuickLaunchButton 类导入成功")
    print(f"QuickLaunchButton 的方法: {[m for m in dir(QuickLaunchButton) if not m.startswith('_')]}")
    
    app = QApplication(sys.argv)
    btn = QuickLaunchButton("测试", "test_path", None)
    
    print(f"\nQuickLaunchButton 实例的方法: {[m for m in dir(btn) if not m.startswith('_')]}")
    
    if hasattr(btn, 'rename_app'):
        print("\n✓ rename_app 方法存在")
    else:
        print("\n✗ rename_app 方法不存在")
        
    if hasattr(btn, 'delete_app'):
        print("✓ delete_app 方法存在")
    else:
        print("✗ delete_app 方法不存在")
        
    if hasattr(btn, 'show_context_menu'):
        print("✓ show_context_menu 方法存在")
    else:
        print("✗ show_context_menu 方法不存在")
        
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
