import subprocess
import os

# 切换到项目目录
os.chdir(r"D:\code\py\aiAt")

# 检查是否有更改
result1 = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
has_changes = bool(result1.stdout.strip())

if not has_changes:
    # 检查未跟踪的文件
    result2 = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'], capture_output=True, text=True)
    has_changes = bool(result2.stdout.strip())

print(f"Has changes: {has_changes}")
if has_changes:
    print("Found changes, will commit...")
    subprocess.run(['git', 'add', '-A'])
    subprocess.run(['git', 'commit', '-m', 'Claude Code auto commit: test from python', '--no-verify'])
    print("Commit completed")
else:
    print("No changes found")