"""Every permissible order, using only a set of directed adjacencies. No boundary or frequency terms."""
def search(t,adj,missing):
    # One wildcard at most. If it repeats a given sign, set union collapses duplicate derivations.
    out=set()
    def walk(prefix,remaining,wild):
        if not remaining and not wild:
            out.add(prefix);return
        allowed=adj[prefix[-1]] if prefix else adj.keys()
        for x in remaining.intersection(allowed):
            walk(prefix+(x,),remaining-{x},wild)
        if wild:
            for x in allowed:
                if not remaining or not adj[x].isdisjoint(remaining):walk(prefix+(x,),remaining,False)
    walk((),set(t),missing)
    return out
