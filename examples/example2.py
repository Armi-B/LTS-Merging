# LTS1
lts1 = LTS("LTS1")

A = State("A")
B = State("B")
C = State("C")
D = State("D")
E = State("E")

# transitions
A.add_outgoing_transition("x", "B")
A.add_outgoing_transition("m", "D")
B.add_outgoing_transition("y", "C")
C.add_incoming_transition("y", "B")
D.add_outgoing_transition("z", "E")
E.add_incoming_transition("z", "D")
B.add_incoming_transition("x", "A")
D.add_incoming_transition("m", "A")

for s in [A, B, C, D, E]:
    lts1.add_state(s)


# LTS2
lts2 = LTS("LTS2")

P = State("P")
Q = State("Q")
R = State("R")
S = State("S")
T = State("T")

P.add_outgoing_transition("x", "Q")
P.add_outgoing_transition("m", "S")
Q.add_outgoing_transition("y", "R")
R.add_incoming_transition("y", "Q")
S.add_outgoing_transition("z", "T")
T.add_incoming_transition("z", "S")
Q.add_incoming_transition("x", "P")
S.add_incoming_transition("m", "P")

for s in [P, Q, R, S, T]:
    lts2.add_state(s)

run_test_v3(lts1, lts2)
#run_ga_experiment_variable_len(runs=5000, generations=30, population_size=50, initial_pop_rate=0.15, lts1=lts1, lts2=lts2);
