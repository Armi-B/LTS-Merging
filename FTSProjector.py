import re
from collections import defaultdict, deque


class FTSProjector:

    def __init__(self, config_file):
        """
        config_file: path to .config file
        """
        self.config = self._load_config(config_file)
        self.states = set()
        self.transitions = []
        self.initial_state = None

    # --------------------------------------------------
    # Load configuration file
    # --------------------------------------------------

    def _load_config(self, config_file):
        features = set()

        with open(config_file, "r") as f:
            for line in f:
                feature = line.strip()
                if feature:  # ignore empty lines
                    features.add(feature)

        return features

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def project(self, input_dot, output_dot):
        self._parse_dot(input_dot)
        self._filter_reachable()
        self._write_dot(output_dot)
        print("Projection complete.")

    # --------------------------------------------------
    # Parsing
    # --------------------------------------------------

    def _parse_dot(self, input_dot):
        with open(input_dot, "r") as f:
            lines = f.readlines()

        for line in lines:
            line = line.strip()

            # ---- Detect states ----
            state_match = re.match(r'(state\d+)\s*\[.*\];', line)
            if state_match:
                state = state_match.group(1)
                self.states.add(state)

                if "color=green" in line:
                    self.initial_state = state

            # ---- Detect transitions ----
            trans_match = re.match(
                r'(state\d+)\s*->\s*(state\d+)\s*\[ label="(.*)/(.*)" \];',
                line
            )

            if trans_match:
                src, tgt, action, condition = trans_match.groups()

                if self._evaluate_condition(condition):
                    self.transitions.append((src, tgt, action.strip()))

    # --------------------------------------------------
    # Boolean evaluator
    # --------------------------------------------------

    def _evaluate_condition(self, condition):
        condition = condition.strip()

        condition = condition.replace("&&", " and ")
        condition = condition.replace("||", " or ")
        condition = condition.replace("!", " not ")
        condition = condition.replace("true", "True")

        tokens = set(re.findall(r'\b[A-Za-z_]\w*\b', condition))

        for token in tokens:
            if token not in {"and", "or", "not", "True", "False"}:
                value = str(token in self.config)
                condition = re.sub(r'\b' + token + r'\b', value, condition)

        try:
            return eval(condition)
        except:
            return False

    # --------------------------------------------------
    # Reachability filtering
    # --------------------------------------------------

    def _filter_reachable(self):
        reachable = set()
        adj = defaultdict(list)

        for src, tgt, _ in self.transitions:
            adj[src].append(tgt)

        if self.initial_state:
            queue = deque([self.initial_state])
            reachable.add(self.initial_state)

            while queue:
                s = queue.popleft()
                for nxt in adj[s]:
                    if nxt not in reachable:
                        reachable.add(nxt)
                        queue.append(nxt)

        self.transitions = [
            (s, t, a)
            for s, t, a in self.transitions
            if s in reachable and t in reachable
        ]

        self.states = reachable

    # --------------------------------------------------
    # Write DOT
    # --------------------------------------------------

    def _write_dot(self, output_dot):
        with open(output_dot, "w") as f:
            f.write("digraph G {\n")
            f.write("rankdir=LR;\n")

            for state in sorted(self.states):
                if state == self.initial_state:
                    f.write(f'{state} [style=filled, color=green];\n')
                else:
                    f.write(f'{state};\n')

            for src, tgt, action in self.transitions:
                f.write(f'{src} -> {tgt} [label="{action}"];\n')

            f.write("}\n")