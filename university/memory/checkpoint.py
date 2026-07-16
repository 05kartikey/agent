from langgraph.checkpoint.sqlite import SqliteSaver
from contextlib import ExitStack
db_path="uni_chat.db"

_stack=ExitStack()

memory=_stack.enter_context(SqliteSaver.from_conn_string(db_path))