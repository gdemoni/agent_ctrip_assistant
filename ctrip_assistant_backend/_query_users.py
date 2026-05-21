import pymysql

conn = pymysql.connect(
    host='127.0.0.1', port=3306,
    user='root', password='@Zhangshuhao520',
    database='test_db4', charset='utf8mb4'
)
c = conn.cursor()
c.execute('SELECT id, username, LEFT(password, 20), phone, email, real_name FROM t_usermodel')
rows = c.fetchall()
print('=== MySQL test_db4 / t_usermodel ===')
print(f'共 {len(rows)} 个用户:\n')
for r in rows:
    print(f'ID: {r[0]} | 用户名: {r[1]} | 密码前20位: {r[2]} | 手机: {r[3]} | 邮箱: {r[4]} | 姓名: {r[5]}')
conn.close()
print('\n注意：密码存储的是 bcrypt 哈希值，无法反推明文。')
print('系统默认密码参考: development.yml -> DEFAULT_PASSWORD = 123123')
