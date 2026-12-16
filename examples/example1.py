# Test similarity_v1 function

# Create LTS1: a--l1-->b, b--l2-->c, d--l3-->c, c--l4-->e
lts1 = LTS("LTS1")

# Create states for LTS1
a = State('a')
b = State('b')
c = State('c')
d = State('d')
e = State('e')

# Add transitions: a--l1-->b
a.add_outgoing_transition('l1', 'b')
b.add_incoming_transition('l1', 'a')

# Add transitions: b--l2-->c
b.add_outgoing_transition('l2', 'c')
c.add_incoming_transition('l2', 'b')

# Add transitions: d--l3-->c
d.add_outgoing_transition('l3', 'c')
c.add_incoming_transition('l3', 'd')

# Add transitions: c--l4-->e
c.add_outgoing_transition('l4', 'e')
e.add_incoming_transition('l4', 'c')

# Add states to LTS1
lts1.add_state(a)
lts1.add_state(b)
lts1.add_state(c)
lts1.add_state(d)
lts1.add_state(e)

# Create LTS2: g--l9-->f, f--l4-->k, l--l2-->f
lts2 = LTS("LTS2")

# Create states for LTS2
g = State('g')
f = State('f')
k = State('k')
l_state = State('l')

# Add transitions: g--l9-->f
g.add_outgoing_transition('l9', 'f')
f.add_incoming_transition('l9', 'g')

# Add transitions: f--l4-->k
f.add_outgoing_transition('l4', 'k')
k.add_incoming_transition('l4', 'f')

# Add transitions: l--l2-->f
l_state.add_outgoing_transition('l2', 'f')
f.add_incoming_transition('l2', 'l')

# Add states to LTS2
lts2.add_state(g)
lts2.add_state(f)
lts2.add_state(k)
lts2.add_state(l_state)

# Calculate similarity_v1 between state f and state c
print("State c transitions:")
print(f"  Incoming: {c.get_incoming_transition_labels()}")
print(f"  Outgoing: {c.get_outgoing_transition_labels()}")

print("\nState f transitions:")
print(f"  Incoming: {f.get_incoming_transition_labels()}")
print(f"  Outgoing: {f.get_outgoing_transition_labels()}")

similarity = similarity_v1(f, c)
print(f"\nSimilarity v1(f, c) = {similarity}")


print(f"\nExpected: 0.5 (2 matching transitions / 4 total adjacent transitions)")
