import traceback
import sys

try:
    import taiji
    taiji.main()
except Exception as e:
    print('Error:', e)
    traceback.print_exc()
    input('Press Enter to exit...')
