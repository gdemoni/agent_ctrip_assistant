from db import engine, DBModelBase
from db.system_mgt.models import UserModel

# 自动创建所有表
DBModelBase.metadata.create_all(bind=engine)
print("表创建完成")
