import nbformat as nbf
from nbclient import NotebookClient
def build(path, cells, cwd="notebooks"):
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"]={"name":"python3","display_name":"Python 3","language":"python"}
    nb.cells=[nbf.v4.new_markdown_cell(s) if t=="md" else nbf.v4.new_code_cell(s) for t,s in cells]
    NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata":{"path":cwd}}).execute()
    nbf.write(nb, path)
    print("ok", path)
