class State:
    
    def __init__(self, state_id):

        self.id = state_id
        self.incoming_transitions = {} 
        self.outgoing_transitions = {}  
    
    def add_incoming_transition(self, transition_label, prestate_id):

        self.incoming_transitions[transition_label] = prestate_id
    
    def add_outgoing_transition(self, transition_label, nextstate_id):

        self.outgoing_transitions[transition_label] = nextstate_id
    
    def get_incoming_transition_labels(self):

        return list(self.incoming_transitions.keys())
    
    def get_outgoing_transition_labels(self):

        return list(self.outgoing_transitions.keys())
    
    def __repr__(self):
        return f"State(id={self.id}, incoming={len(self.incoming_transitions)}, outgoing={len(self.outgoing_transitions)})"