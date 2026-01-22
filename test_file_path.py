from security.data_filter import DataFilter

df = DataFilter()
result = df.filter_text('Windows路径: C:\\Users\\Admin\\secret.txt')
print(repr(result))