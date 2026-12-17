import time
from enigma_machine import EnigmaMachine
class EnigmaBreaker:
    def find_valid_crib_positions(self, ciphertext, crib):
        valid_positions = []
        for i in range(len(ciphertext) - len(crib) + 1):
            overlap = ciphertext[i:i+len(crib)]
            clash = False
            for c1, c2 in zip(overlap, crib):
                if c1 == c2:
                    clash = True
                    break
            if not clash:
                valid_positions.append(i)
        return valid_positions

    def crack_rotor_offsets(self, ciphertext, crib, day_data):
        start_time = time.time()
        attempts = 0
        
        for o3 in range(26):
            for o2 in range(26):
                for o1 in range(26):
                    attempts += 1
                    
                    machine = EnigmaMachine()
                    machine.rotor_3 = machine.rotor_pool[day_data["rotors"][0]]
                    machine.rotor_2 = machine.rotor_pool[day_data["rotors"][1]]
                    machine.rotor_1 = machine.rotor_pool[day_data["rotors"][2]]
                    machine.offset_3 = o3
                    machine.offset_2 = o2
                    machine.offset_1 = o1
                    
                    machine.plugboard_settings = {}
                    pairs = day_data["plugs"].split()
                    for pair in pairs:
                        machine.plugboard_settings[pair[0]] = pair[1]
                        machine.plugboard_settings[pair[1]] = pair[0]
                        
                    decrypted = ""
                    for char in ciphertext[:len(crib)]:
                        decrypted += machine.encrypt_letter(char)
                        
                    if decrypted == crib:
                        end_time = time.time()
                        return {
                            "cracked_offsets": (o3, o2, o1),
                            "time_seconds": round(end_time - start_time, 3),
                            "attempts": attempts
                        }
        return None
