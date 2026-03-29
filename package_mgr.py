#!/usr/bin/env python3
"""Dependency-resolving package manager with SAT-like constraint solving."""
import sys
from collections import defaultdict

class Package:
    def __init__(self, name, version, deps=None):
        self.name, self.version = name, version
        self.deps = deps or []  # [(name, version_constraint)]
    def __repr__(self): return f"{self.name}@{self.version}"

class Registry:
    def __init__(self): self.packages = defaultdict(list)
    def publish(self, pkg): self.packages[pkg.name].append(pkg)
    def find(self, name, constraint=None):
        pkgs = self.packages.get(name, [])
        if constraint:
            op, ver = constraint[0], constraint[1:]
            if op == '=': pkgs = [p for p in pkgs if p.version == ver]
            elif op == '>': pkgs = [p for p in pkgs if p.version > ver]
            elif op == '<': pkgs = [p for p in pkgs if p.version < ver]
            elif op == '^': pkgs = [p for p in pkgs if p.version.split('.')[0] == ver.split('.')[0] and p.version >= ver]
        return sorted(pkgs, key=lambda p: p.version, reverse=True)

class Resolver:
    def __init__(self, registry): self.registry = registry
    def resolve(self, requirements):
        resolved = {}; unresolved = list(requirements)
        while unresolved:
            name, constraint = unresolved.pop(0)
            if name in resolved: continue
            candidates = self.registry.find(name, constraint)
            if not candidates: raise Exception(f"No package found: {name} {constraint}")
            pkg = candidates[0]; resolved[name] = pkg
            for dep_name, dep_constraint in pkg.deps:
                if dep_name not in resolved: unresolved.append((dep_name, dep_constraint))
        return resolved

def main():
    reg = Registry()
    reg.publish(Package("web-framework", "2.1.0", [("http-lib","^1.0"),("json-lib","^2.0")]))
    reg.publish(Package("web-framework", "2.0.0", [("http-lib","^1.0")]))
    reg.publish(Package("http-lib", "1.5.0", [("socket-lib","=1.0.0")]))
    reg.publish(Package("http-lib", "1.3.0"))
    reg.publish(Package("json-lib", "2.1.0")); reg.publish(Package("json-lib", "2.0.0"))
    reg.publish(Package("socket-lib", "1.0.0"))
    resolver = Resolver(reg)
    result = resolver.resolve([("web-framework", "^2.0")])
    print("Resolved dependencies:")
    for name, pkg in sorted(result.items()):
        deps = [f"{d[0]}{d[1]}" for d in pkg.deps]
        print(f"  {pkg} -> {deps}")

if __name__ == "__main__": main()
