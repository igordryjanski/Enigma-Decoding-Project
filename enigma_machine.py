class EnigmaMachine:
    def __init__(self):
        self.alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        self.trace_log = []
        
        # All 5 historical wartime rotor wirings available to the German military Source: https://en.wikipedia.org/wiki/Enigma_rotor_details
        self.rotor_pool = {
            "I":   {"wiring": "EKMFLGDQVZNTOWYHXUSPAIBRCJ", "notch": "Q"},
            "II":  {"wiring": "AJDKSIRUXBLHWTMCQGZNPYFVOE", "notch": "E"},
            "III": {"wiring": "BDFHJLCPRTXVZNYEIWGAKMUSQO", "notch": "V"},
            "IV":  {"wiring": "ESOVPZJAYQUIRHXLNFTGKDCMWB", "notch": "J"},
            "V":   {"wiring": "VZBRGITYUPSDNHLXAWMJQOFECK", "notch": "Z"}
        }
        self.reflector = "YRUHQSLDPXNGOKMIEBFZCWVJAT"
        
        self.rotor_1 = ""  # Fast (Right)
        self.rotor_2 = ""  # Middle
        self.rotor_3 = ""  # Slow (Left)
        self.offset_1 = 0
        self.offset_2 = 0
        self.offset_3 = 0
        self.plugboard_settings = {}

    def log(self, text):
        self.trace_log.append(text)

    def load_historical_key(self, day_data):
        # 1. Set Rotors
        self.rotor_3 = self.rotor_pool[day_data["rotors"][0]]
        self.rotor_2 = self.rotor_pool[day_data["rotors"][1]]
        self.rotor_1 = self.rotor_pool[day_data["rotors"][2]]
        
        # 2. Set Ring Positions
        self.offset_3 = day_data["rings"][0] - 1
        self.offset_2 = day_data["rings"][1] - 1
        self.offset_1 = day_data["rings"][2] - 1
        
        # 3. Parse Plugboard Pairs
        self.plugboard_settings = {}
        pairs = day_data["plugs"].split()
        for pair in pairs:
            char1, char2 = pair[0], pair[1]
            self.plugboard_settings[char1] = char2
            self.plugboard_settings[char2] = char1

    def plugboard(self, char):
        return self.plugboard_settings.get(char, char)

    def step_rotors(self):
        r1 = self.alphabet[self.offset_1]
        r2 = self.alphabet[self.offset_2]

        middle_will_step = r1 == self.rotor_1["notch"]
        left_will_step = r2 == self.rotor_2["notch"]

        if left_will_step:
            self.offset_3 = (self.offset_3 + 1) % 26
            self.offset_2 = (self.offset_2 + 1) % 26
        elif middle_will_step:
            self.offset_2 = (self.offset_2 + 1) % 26

        self.offset_1 = (self.offset_1 + 1) % 26

    def pass_forward(self, char, rotor_wiring, offset):
        char_index = self.alphabet.index(char)
        entry_pin = (char_index + offset) % 26
        scrambled_char = rotor_wiring["wiring"][entry_pin]
        scrambled_index = self.alphabet.index(scrambled_char)
        exit_pin = (scrambled_index - offset) % 26
        return self.alphabet[exit_pin]

    def pass_backward(self, char, rotor_wiring, offset):
        char_index = self.alphabet.index(char)
        entry_pin = (char_index + offset) % 26
        target_char = self.alphabet[entry_pin]
        reverse_index = rotor_wiring["wiring"].index(target_char)
        exit_pin = (reverse_index - offset) % 26
        return self.alphabet[exit_pin]

    def encrypt_letter(self, char):
        if char not in self.alphabet:
            return char
        self.trace_log.append(f"\nINPUT: {char}")
        self.step_rotors()

        signal = self.plugboard(char)
        self.log(f"Plugboard: {char} → {signal}")

        signal = self.pass_forward(signal, self.rotor_1, self.offset_1)
        self.log(f"Rotor I: → {signal}")
        signal = self.pass_forward(signal, self.rotor_2, self.offset_2)
        self.log(f"Rotor II: → {signal}")
        signal = self.pass_forward(signal, self.rotor_3, self.offset_3)
        self.log(f"Rotor III: → {signal}")

        idx = self.alphabet.index(signal)
        signal = self.reflector[idx]
        self.log(f"Reflector: → {signal}")

        signal = self.pass_backward(signal, self.rotor_3, self.offset_3)
        self.log(f"Back III: → {signal}")
        signal = self.pass_backward(signal, self.rotor_2, self.offset_2)
        self.log(f"Back II: → {signal}")
        signal = self.pass_backward(signal, self.rotor_1, self.offset_1)
        self.log(f"Back I: → {signal}")

        signal = self.plugboard(signal)
        self.log(f"Plugboard final: → {signal}")
        self.trace_log.append(f"OUTPUT: {signal}")

        return signal

    def encrypt_message(self, message):
        self.trace_log = []
        result = "".join(self.encrypt_letter(char) for char in message.upper())
        with open("enigma_trace.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(self.trace_log))
        return result
