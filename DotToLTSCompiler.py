import re
from State import State
from LTS import LTS


class DotToLTSCompiler:

    STATE_PATTERN = re.compile(r'^\s*(state\d+)\s*(?:\[(.*?)\])?;')
    TRANSITION_PATTERN = re.compile(
        r'^\s*(state\d+)\s*->\s*(state\d+)\s*\[label="(.+?)"\];'
    )

    def __init__(self):
        self.states = {}
        self.initial_state_id = None
        self.current_lts_name = None

    def compile(self, filepath, lts_name="CompiledLTS"):

        self.current_lts_name = lts_name
        lts = LTS(self.current_lts_name)

        # Reset internal storage
        self.states = {}
        self.initial_state_id = None

        with open(filepath, "r") as f:
            for line in f:
                self._parse_line(line)

        # Add states to LTS
        for state in self.states.values():
            lts.add_state(state)

        # -------- FIX: set initial state --------
        if self.initial_state_id is not None:
            lts.set_initial_state_by_id(self.initial_state_id)
        else:
            raise ValueError("No initial state found (color=green).")

        lts.update_max_degree()

        return lts

    def _rename_state(self, original_id):
        return f"{original_id}_{self.current_lts_name}"

    def _parse_line(self, line):

        # --------- State Detection ---------
        state_match = self.STATE_PATTERN.match(line)
        if state_match:
            original_id = state_match.group(1)
            attributes = state_match.group(2)

            renamed_id = self._rename_state(original_id)

            if renamed_id not in self.states:
                self.states[renamed_id] = State(renamed_id)

            # Detect initial state
            if attributes and "color=green" in attributes:
                self.initial_state_id = renamed_id

            return

        # --------- Transition Detection ---------
        transition_match = self.TRANSITION_PATTERN.match(line)
        if transition_match:
            src_original, dst_original, label = transition_match.groups()

            src = self._rename_state(src_original)
            dst = self._rename_state(dst_original)

            if src not in self.states:
                self.states[src] = State(src)

            if dst not in self.states:
                self.states[dst] = State(dst)

            self.states[src].add_outgoing_transition(label, dst)
            self.states[dst].add_incoming_transition(label, src)