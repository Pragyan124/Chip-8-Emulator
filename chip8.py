import numpy as np
import random
#create a class of Chip8

class Chip8:
    def __init__(self):
        self.memory = np.zeros(4096, dtype=np.uint8)
        self.V = np.zeros(16, dtype=np.uint8) 
        self.I = 0
        self.pc = 0x200
        self.framebuffer = np.zeros((32,64), dtype=np.uint8)
        self.delay_timer = 0
        self.sound_timer = 0
        self.stack = []
        self.keys = np.zeros(16, dtype=np.uint8)
        self.draw_flag = False

        self.fontset = [
            0xF0, 0x90, 0x90, 0x90, 0xF0,  # 0
            0x20, 0x60, 0x20, 0x20, 0x70,  # 1
            0xF0, 0x10, 0xF0, 0x80, 0xF0,  # 2
            0xF0, 0x10, 0xF0, 0x10, 0xF0,  # 3
            0x90, 0x90, 0xF0, 0x10, 0x10,  # 4
            0xF0, 0x80, 0xF0, 0x10, 0xF0,  # 5
            0xF0, 0x80, 0xF0, 0x90, 0xF0,  # 6
            0xF0, 0x10, 0x20, 0x40, 0x40,  # 7
            0xF0, 0x90, 0xF0, 0x90, 0xF0,  # 8
            0xF0, 0x90, 0xF0, 0x10, 0xF0,  # 9
            0xF0, 0x90, 0xF0, 0x90, 0x90,  # A
            0xE0, 0x90, 0xE0, 0x90, 0xE0,  # B
            0xF0, 0x80, 0x80, 0x80, 0xF0,  # C
            0xE0, 0x90, 0x90, 0x90, 0xE0,  # D
            0xF0, 0x80, 0xF0, 0x80, 0xF0,  # E
            0xF0, 0x80, 0xF0, 0x80, 0x80   # F
        ]

        for i in range(len(self.fontset)):
            self.memory[i] = self.fontset[i]

    def load_rom(self,path):
        with open(path,"rb") as f:
            rom = f.read()
        for i, byte in enumerate(rom):
            self.memory[0x200 + i] = byte
        print(f"Loaded Rom: {path} ({len(rom)} bytes)")

    def fetch_opcode(self):
        high = int(self.memory[self.pc])
        low  = int(self.memory[self.pc + 1])
        return (high << 8) | low
    
    def cycle(self):
        if self.pc + 1 >= len(self.memory):
            print(f" PC {self.PC} OUT OF RANGE,HALTING.")
            return
        
        opcode = self.fetch_opcode()
        self.pc +=2
        self.decode_execute(opcode)

        if self.delay_timer > 0:
            self.delay_timer -= 1
        if self.sound_timer > 0:
            self.sound_timer -= 1

    def decode_execute(self, opcode):
        nnn = opcode & 0x0FFF   #12-bit address
        n = opcode & 0x000F   #4bit number
        x = (opcode & 0x0F00) >> 8 #refister X
        y = (opcode & 0x00F0) >> 4 #register Y
        kk = opcode & 0x00FF #8-bit immediate value


        if opcode == 0x00E0: #CLS
            self.framebuffer = np.zeros((32,64), dtype=np.uint8)
            self.draw_flag = True

        elif  opcode == 0x00EE: #RET
            self.pc = self.stack.pop()

        elif opcode & 0xF000 == 0x1000: #JP addr
            self.pc = nnn
        
        elif opcode & 0xF000 == 0x2000: #CALL addr
            self.stack.append(self.pc)
            self.pc = nnn

        elif opcode & 0xF000 == 0x3000: #SE Vx, byte
            if self.V[x] == kk:
                self.pc +=2 

        elif opcode & 0xF000 == 0x4000: #SNE Vx, byte
            if self.V[x] != kk:
                self.pc +=2 

        
        elif opcode & 0xF000 == 0x5000: #SE Vx, Vy
            if self.V[x] == self.V[y]:
                self.pc +=2

        elif opcode & 0xF000 == 0x6000: #LD Vx, byte
            self.V[x] = kk

        elif opcode & 0xF000 == 0x7000: # ADD Vx, byte
            self.V[x] = (self.V[x] + kk) & 0xFF # to prevent overflow

        elif opcode & 0xF000 == 0x8000:
            if n == 0x0:
                self.V[x] = self.V[y]
            elif n == 0x1:
                self.V[x] |= self.V[y]
            elif n == 0x2:
                self.V[x] &= self.V[y]
            elif n == 0x3:
                self.V[x] ^= self.V[y]
            elif n == 0x4:
                total = self.V[x] + self.V[y]
                self.V[0xF] = 1 if total > 255 else 0
                self.V[x] = total & 0xFF
            elif n == 0x5:
                self.V[0xF] = 1 if self.V[x] > self.V[y] else 0
                self.V[x] = (self.V[x] - self.V[y]) & 0xFF
            elif n == 0x6:
                self.V[0xF] = self.V[x] & 0x1
                self.V[x] >>= 1
            elif n == 0x7:
                self.V[0xF] = 1 if self.V[y] > self.V[x] else 0
                self.V[x] = (self.V[y] - self.V[x]) & 0xFF
            elif n == 0xE:
                self.V[0xF] = (self.V[x] & 0x80) >> 7
                self.V[x] = (self.V[x] << 1) & 0xFF
            else:
                print(f"Unknown opcode [0x8000]: {opcode:X}")

        elif opcode & 0xF000 == 0x9000: # SNE Vx, Vy
            if self.V[x] != self.V[y]:
                self.pc += 2

        elif opcode & 0xF000 == 0xA000: #LD I, addr
            self.I = nnn

        elif opcode & 0xF000 == 0xB000:  # JP V0, addr
            self.pc = nnn + self.V[0]

        elif opcode & 0xF000 == 0xC000:  # RND Vx, byte
            self.V[x] = random.randint(0, 255) & kk

        elif opcode & 0xF000 == 0xE000:
            if kk == 0x9E:  # SKP Vx
                if self.keys[self.V[x]] == 1:
                    self.pc += 2
            elif kk == 0xA1:  # SKNP Vx
                if self.keys[self.V[x]] == 0:
                    self.pc += 2

        elif opcode & 0xF000 == 0xD000:  # DRW Vx, Vy, nibble
            self.V[0xF] = 0
            for row in range(n):
                pixel = self.memory[self.I + row]
                for col in range(8):
                    if (pixel & (0x80 >> col)) != 0:
                        px = (self.V[x] + col) % 64
                        py = (self.V[y] + row) % 32
                        if self.framebuffer[py][px] == 1:
                            self.V[0xF] = 1
                        self.framebuffer[py][px] ^= 1
            self.draw_flag = True
        
        elif opcode & 0xF000 == 0xF000:
            if kk == 0x07:
                self.V[x] = self.delay_timer
            elif kk == 0x0A:
                pressed = False
                for i in range(16):
                    if self.keys[i]:
                        self.V[x] = i
                        pressed = True
                if not pressed:
                    self.pc -= 2
            elif kk == 0x15:
                self.delay_timer = self.V[x]
            elif kk == 0x18:
                self.sound_timer = self.V[x]
            elif kk == 0x1E:
                self.I = (int(self.I) + int(self.V[x])) & 0xFFF
            elif kk == 0x29:
                self.I = self.V[x] * 5
            elif kk == 0x33:
                value = self.V[x]
                self.memory[self.I] = value // 100
                self.memory[self.I + 1] = (value // 10) % 10
                self.memory[self.I + 2] = value % 10
            elif kk == 0x55:
                for i in range(x + 1):
                    self.memory[self.I + i] = self.V[i]
            elif kk == 0x65:
                for i in range(x + 1):
                    self.V[i] = self.memory[self.I + i]
            else:
                print(f"Unknown opcode [0xF000]: {opcode:X}")

        else:
            print(f"Unknown opcode: {opcode:X}")
    
    def get_display(self):
        return self.framebuffer.copy() # to protect the internal display buffer