from __future__ import annotations
import json
import math
from typing import List

# Node Class

class Node():
    def  __init__(self,
                  key        = None,
                  value      = None,
                  leftchild  = None,
                  rightchild = None,
                  parent     = None):
        self.key        = key
        self.value      = value
        self.leftchild  = leftchild
        self.rightchild = rightchild
        self.parent     = parent

# Scapegoat Tree Class.
class SGtree():
    def  __init__(self,
                  a    : int  = None,
                  b    : int  = None,
                  m    : int  = None,
                  n    : int  = None,
                  root : Node = None):
        self.m     = 0
        self.n     = 0
        self.a     = a
        self.b     = b
        self.root  = None

    # For the tree rooted at root, dump the tree to stringified JSON object and return.
    def dump(self) -> str:
        def _to_dict(node) -> dict:
            pk = None
            if node.parent is not None:
                pk = node.parent.key
            return {
                "k": node.key,
                "v": node.value,
                "l": (_to_dict(node.leftchild)  if node.leftchild  is not None else None),
                "r": (_to_dict(node.rightchild) if node.rightchild is not None else None)
            }
        if self.root == None:
            dict_repr = {}
        else:
            dict_repr = _to_dict(self.root)
        return json.dumps(dict_repr,indent=2)

    def insert(self, key: int, value: str):
        # Insert as with a binary search tree.
        depth = 0
        if self.root is None:
            self.root = Node(key, value)
            self.n += 1
            self.m += 1
        else:
            curr = self.root
            while curr is not None:
                if key < curr.key:
                    if curr.leftchild == None:
                        curr.leftchild = Node(key, value, parent=curr)
                        curr = curr.leftchild
                        self.n += 1
                        depth += 1
                        break
                    else:
                        curr = curr.leftchild
                        depth += 1
                elif key > curr.key:
                    if curr.rightchild == None:
                        curr.rightchild = Node(key, value, parent=curr)
                        curr = curr.rightchild
                        self.n += 1
                        depth += 1
                        break
                    else:
                        curr = curr.rightchild
                        depth += 1
                else:
                    curr.value = value
                    break
        # Check if the inserted node is too deep
        scapegoat = None
        if depth > math.log(self.n, self.b / self.a):
            while curr.parent is not None:
                if SGtree.size(curr) / SGtree.size(curr.parent) > self.a / self.b:
                    scapegoat = curr.parent
                    break
                else:
                    curr = curr.parent
        # If scapegoat is found, rebuild the tree rooted at scapegoat
        if scapegoat is not None:
            parent = scapegoat.parent
            nodes = SGtree.inorder(scapegoat)
            new_subtree = SGtree.rebuild(nodes, scapegoat.parent)
            if scapegoat == self.root:
                self.root = new_subtree
            elif scapegoat == parent.leftchild:
                parent.leftchild = new_subtree
            else:
                parent.rightchild = new_subtree
        
        # Update m
        if self.n > self.m:
            self.m = self.n
        
    def size(node: Node) -> int:
        if node == None:
            return 0
        return 1 + SGtree.size(node.leftchild) + SGtree.size(node.rightchild)
    
    def inorder(node:Node) -> List[Node]:
        if node is None:
            return []
        return SGtree.inorder(node.leftchild) + [node] + SGtree.inorder(node.rightchild)
    
    def rebuild(nodes: List[Node], parent: Node) -> Node:
        if nodes == []:
            return None
        median = len(nodes) // 2
        root = nodes[median]
        root.parent = parent
        root.leftchild = SGtree.rebuild(nodes[:median], root)
        root.rightchild = SGtree.rebuild(nodes[median + 1:], root)
        return root
                 
    def delete(self, key: int):
        if self.root is None:
            return
        curr = self.root
        while curr is not None:
            if key < curr.key:
                curr = curr.leftchild
            elif key > curr.key:
                curr = curr.rightchild
            else: # Key found
                self.n -= 1
                if curr.leftchild is None and curr.rightchild is None: # If key is in a leaf
                    if curr.parent is None: # If the key is the root
                        self.root = None
                    elif curr == curr.parent.leftchild: # If the key is a left child
                        curr.parent.leftchild = None
                    else:
                        curr.parent.rightchild = None # If the key is a right child
                # If the key has one child
                elif curr.leftchild is None or curr.rightchild is None:
                    if curr.parent is None: # If the key is the root
                        if curr.leftchild is not None: 
                            self.root = curr.leftchild
                        else:
                            self.root = curr.rightchild
                        self.root.parent = None
                    elif curr == curr.parent.leftchild: # If the key is a left child
                        if curr.leftchild is not None:
                            curr.parent.leftchild = curr.leftchild
                            curr.leftchild.parent = curr.parent
                        else:
                            curr.parent.leftchild = curr.rightchild
                            curr.rightchild.parent = curr.parent
                    else: # If the key is a right child
                        if curr.leftchild is not None:
                            curr.parent.rightchild = curr.leftchild
                            curr.leftchild.parent = curr.parent
                        else:
                            curr.parent.rightchild = curr.rightchild
                            curr.rightchild.parent = curr.parent
                else: # If the key has two children
                    ios = curr.rightchild # Find the IOS
                    while ios.leftchild is not None:
                        ios = ios.leftchild
                    curr.key = ios.key # Copy the ios to the current node
                    curr.value = ios.value
                    if ios.parent.leftchild == ios: # If ios is a left child
                        ios.parent.leftchild = ios.rightchild
                    else:
                        ios.parent.rightchild = ios.rightchild # If ios is a right child
                    if ios.rightchild is not None:
                        ios.rightchild.parent = ios.parent
                if self.n < (self.a / self.b) * self.m: # Rebuild check
                    nodes = SGtree.inorder(self.root)
                    self.root = SGtree.rebuild(nodes, None)
                    self.m = self.n
                break

    def search(self, search_key: int) -> str:
        if self.root is None:
            return json.dumps(None)
        values = []
        curr = self.root
        while curr is not None:
            values.append(curr.value)
            if search_key < curr.key:
                curr = curr.leftchild
            elif search_key > curr.key:
                curr = curr.rightchild
            else:
                return json.dumps(values)