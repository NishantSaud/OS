class VirtualDrive:
    def __init__(self):
        self.root = {"type": "dir", "children": {
            "home":   {"type": "dir", "children": {}},
            "system": {"type": "dir", "children": {
                "kernel.sim": {"type": "file", "content": "SimOS Kernel v1.0"},
                "scheduler.sim": {"type": "file", "content": "Round Robin | FCFS | Priority"},
            }},
            "tmp":    {"type": "dir", "children": {}},
        }}
        self.cwd_path = []

    def _node(self, path=None):
        node = self.root
        for p in (path if path is not None else self.cwd_path):
            node = node["children"][p]
        return node

    def ls(self, path=None):
        return list(self._node(path)["children"].keys())

    def mkdir(self, name):
        self._node()["children"][name] = {"type": "dir", "children": {}}

    def touch(self, name, content=""):
        self._node()["children"][name] = {"type": "file", "content": content}

    def cat(self, name):
        return self._node()["children"][name]["content"]

    def write(self, name, content):
        if name in self._node()["children"]:
            self._node()["children"][name]["content"] = content
        else:
            self.touch(name, content)

    def delete(self, name):
        del self._node()["children"][name]

    def cd(self, name):
        if name == "..":
            if self.cwd_path:
                self.cwd_path.pop()
        elif name in self._node()["children"]:
            node = self._node()["children"][name]
            if node["type"] == "dir":
                self.cwd_path.append(name)
            else:
                raise ValueError(f"{name} is not a directory")
        else:
            raise ValueError(f"Directory '{name}' not found")

    def pwd(self):
        return "/" + "/".join(self.cwd_path)
