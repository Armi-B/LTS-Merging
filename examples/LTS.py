import State

class LTS:
    
    def __init__(self, name):
        self.name = name
        self.states = []
        self.max_degree = 0
        self.initial_state_index = None
    
    def add_state(self, state):
        self.states.append(state)
        degree = len(state.incoming_transitions) + len(state.outgoing_transitions)
        if degree > self.max_degree:
            self.max_degree = degree

    def set_initial_state_by_id(self, state_id):
        for idx, state in enumerate(self.states):
            if state.id == state_id:
                self.initial_state_index = idx
                return
        raise ValueError(f"Initial state {state_id} not found.")
     
    def set_initial_state(self, index):
        if 0 <= index < len(self.states):
            self.initial_state_index = index
        else:
            raise IndexError("Invalid initial state index")

    def get_initial_state_index(self):
        if self.initial_state_index is None:
            return None
        return self.initial_state_index

    def update_max_degree(self):
        if not self.states:
            self.max_degree = 0
            return
        
        max_deg = 0
        for state in self.states:
            degree = len(state.incoming_transitions) + len(state.outgoing_transitions)
            if degree > max_deg:
                max_deg = degree
        self.max_degree = max_deg

    def number_of_states(self):
        return len(self.states)

    def __repr__(self):
        return (f"LTS(name='{self.name}', "
                f"states={len(self.states)}, "
                f"max_degree={self.max_degree}, "
                f"initial_state_index={self.initial_state_index})")