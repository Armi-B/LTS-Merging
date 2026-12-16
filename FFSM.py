import State

class FM:
    
    def __init__(self, name):

        self.name = name
        self.states_id = []
        self.states = []
        self.products_to_FM_state_map = {}
        self.initial_state_index = None
        
    
    def extract_states_from_match_map(self, LTS1, LTS2, match_map):

        for indx1, indx2 in match_map:
            id1 = LTS1.states[indx1].id
            id2 = LTS2.states[indx2].id

            state_idx_1 = self.products_to_FM_state_map.get(id1)
            state_idx_2 = self.products_to_FM_state_map.get(id2)

            if state_idx_1 is None and state_idx_2 is None:
                self.states_id.append([id1, id2])
                new_idx = len(self.states_id) - 1
                self.products_to_FM_state_map[id1] = new_idx
                self.products_to_FM_state_map[id2] = new_idx

            elif state_idx_1 is not None and state_idx_2 is None:
                self.states_id[state_idx_1].append(id2)
                self.products_to_FM_state_map[id2] = state_idx_1

            elif state_idx_1 is None and state_idx_2 is not None:
                self.states_id[state_idx_2].append(id1)
                self.products_to_FM_state_map[id1] = state_idx_2

            elif state_idx_1 != state_idx_2:
                s1 = self.states_id[state_idx_1]
                s2 = self.states_id[state_idx_2]

                merged = list(set(s1 + s2))
                self.states_id[state_idx_1] = merged

                for sid in merged:
                    self.products_to_FM_state_map[sid] = state_idx_1
                self.states_id.pop(state_idx_2)

                for sid, idx in self.products_to_FM_state_map.items():
                    if idx > state_idx_2:
                        self.products_to_FM_state_map[sid] = idx - 1

    def make_FM_states(self, LTS1, LTS2, match_map):

        idx1 = LTS1.get_initial_state_index()
        idx2 = LTS2.get_initial_state_index()

        if idx1 is None or idx2 is None:
            raise ValueError("One of the LTSs has no initial state")

        forced_pair = (idx1, idx2)

        if forced_pair not in match_map:
            match_map = list(match_map) + [forced_pair]

         
        self.extract_states_from_match_map(LTS1, LTS2, match_map)

        for s in LTS1.states:

            id = s.id
            if id not in self.products_to_FM_state_map:
                self.states_id.append(id)
                self.products_to_FM_state_map[id] = len(self.states_id) - 1 

        for s in LTS2.states:

            id = s.id
            if id not in self.products_to_FM_state_map:
                self.states_id.append(id)
                self.products_to_FM_state_map[id] = len(self.states_id) - 1 

        for group in self.states_id:
            name = ",".join(group)
            self.states.append(State(name))

        init_id = LTS1.states[idx1].id
        self.initial_state_index = self.products_to_FM_state_map[init_id]

    def make_FM_transitions(self, LTS1, LTS2):

        # (src_idx, dst_idx, label) -> set(products)
        transition_buffer = {}

        def collect(lts, product_name):
            for s in lts.states:
                src_idx = self.products_to_FM_state_map[s.id]
                for label, next_state in s.outgoing_transitions.items():
                    dst_idx = self.products_to_FM_state_map[next_state]
                    key = (src_idx, dst_idx, label)
                    if key not in transition_buffer:
                        transition_buffer[key] = set()
                    transition_buffer[key].add(product_name)

        collect(LTS1, "p1")
        collect(LTS2, "p2")

        # materialize transitions into FM states
        for (src_idx, dst_idx, label), products in transition_buffer.items():

            if len(products) == 2:
                final_label = f"{label}: {LTS1.name} || {LTS2.name}"
            else:
                final_label = f"{label}: {next(iter(products))}"

            src_state = self.states[src_idx]
            dst_state = self.states[dst_idx]

            src_state.add_outgoing_transition(final_label, dst_state.id)
            dst_state.add_incoming_transition(final_label, src_state.id)  

    def make_FM_of(self, LTS1, LTS2, match_map):
    
        self.make_FM_states(LTS1, LTS2, match_map)
        self.make_FM_transitions(LTS1, LTS2)

    def number_of_states(self):
        return self.states.count();

