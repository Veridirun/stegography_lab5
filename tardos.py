import numpy as np
import math
import random

class Tardos:
    def __init__(self, CNT, c0, eps):
        random.seed()
        self.N = CNT
        self.k = math.ceil(math.log(1 / eps))
        self.c = c0
        self.CodeLength = 100 * self.c * self.c * self.k
        self.P = [0.0] * self.CodeLength
        self.Code = [['0'] * self.CodeLength for _ in range(CNT)]
        self.Clear()
        # self.Z = math.sqrt(self.CodeLength * math.log(self.N / eps))
        self.Z = 20*self.c*math.log2(1/eps)

    def Clear(self):
        for i in range(self.N):
            for j in range(self.CodeLength):
                self.Code[i][j] = '0'

    def getRND(self, a, b):
        return random.uniform(a, b)

    def sqr(self, x):
        return x * x

    def GenOne(self, prob):
        return '1' if random.random() < prob else '0'

    def CalcScore(self, i, y):
        score = 0
        for j in range(self.CodeLength):
            if self.Code[i][j] == '1':
                U = math.sqrt((1 - self.P[j]) / self.P[j])
            else:
                U = -math.sqrt(self.P[j] / (1 - self.P[j]))
            score += int(y[j]) * U
        return score

    def ShowCodeTable(self):
        for i in range(self.N):
            for j in range(self.CodeLength):
                print(self.Code[i][j], end='')
            print("\n")
        print(f"Length={self.CodeLength}")

    def ShowCodeWord(self, i):
        for j in range(self.CodeLength):
            print(f"{self.Code[i][j]} ", end='')
        print()

    def Info(self):
        print(f"Total {self.N} users.")
        print(f"CodeLength {self.CodeLength} bits.")
        print(f"Collision limit = {self.c} users.")

    def BuildCode(self):
        t = 1.0 / (300.0 * self.c)
        t_ = math.asin(math.sqrt(t))
        
        for j in range(self.CodeLength):
            r = self.getRND(t_, math.pi / 2 - t_)
            self.P[j] = self.sqr(math.sin(r))
        
        for i in range(self.N):
            for j in range(self.CodeLength):
                self.Code[i][j] = self.GenOne(self.P[j])

    def Collide2(self, a, b):
        y = ['0'] * self.CodeLength
        for j in range(self.CodeLength):
            if self.Code[a][j] != self.Code[b][j]:
                y[j] = str(random.randint(0, 1))
            else:
                y[j] = self.Code[a][j]
        return ''.join(y)
    
    def Collide(self, *args):
        if len(args) == 1 and isinstance(args[0], list):
            users = args[0]
        else:
            users = args
    
        if not users:
            return '0' * self.CodeLength
        
        y = ['0'] * self.CodeLength
        
        for j in range(self.CodeLength):
            # Собираем биты всех пользователей на позиции j
            bits = set(self.Code[user][j] for user in users)
            
            if len(bits) == 1:
                # Все биты одинаковые - берем этот бит
                y[j] = self.Code[users[0]][j]
            else:
                # Биты разные - выбираем случайный бит
                y[j] = str(random.randint(0, 1))
        
        return ''.join(y)

    def DetectPrint(self, y, collide_users):
        scores = []
        for i in range(self.N):
            score = self.CalcScore(i, y)
            scores.append((score, i))
        
        # sort by score descending
        scores.sort(reverse=True, key=lambda x: x[0])
        
        # show
        #for i in range(min(collide_users, len(scores))):
        for i in range(len(scores)):
            score, user = scores[i]
            print(f"[{user} {score:.4f}] ", end='')
        print()

    def Detect(self, y, collide_users):
        scores = []
        for i in range(self.N):
            score = self.CalcScore(i, y)
            scores.append((score, i))
        
        # sort by score descending
        scores.sort(reverse=True, key=lambda x: x[0])
        
        users = []
        # for i in range(min(collide_users, len(scores))):
        for i in range(len(scores)):
            score, user = scores[i]
            if score > self.Z:
                users.append(user)
        return users
