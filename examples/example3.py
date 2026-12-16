lts1 = LTS("LTS1_ex2")

A = State("A")
B = State("B")
C = State("C")
D = State("D")

A.add_outgoing_transition("x", "B")
A.add_outgoing_transition("x", "C")
B.add_outgoing_transition("y", "D")
C.add_outgoing_transition("y", "D")

B.add_incoming_transition("x", "A")
C.add_incoming_transition("x", "A")
D.add_incoming_transition("y", "B")
D.add_incoming_transition("y", "C")

for s in [A, B, C, D]:
    lts1.add_state(s)


lts2 = LTS("LTS2_ex2")

P = State("P")
Q = State("Q")
R = State("R")

P.add_outgoing_transition("x", "Q")
Q.add_outgoing_transition("y", "R")

Q.add_incoming_transition("x", "P")
R.add_incoming_transition("y", "Q")

for s in [P, Q, R]:
    lts2.add_state(s)