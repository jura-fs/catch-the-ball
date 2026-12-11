from collections import deque
from game import Game 
import torch
import torch.nn as nn
import torch.optim as optim
import random
import time
import os




class GAMENN:
    def __init__(self, is_training):
        self.policy_net = NeuralNetwork([8, 128, 128, 3])
        self.target_net = NeuralNetwork([8, 128, 128, 3])
        self.target_net.load_state_dict(self.policy_net.state_dict())
        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.policy_net.parameters(), lr=0.001, 
        weight_decay=0.0001) 
        self.batch_size = 64
        self.step_count = 0
        self.network_sync_rate = 100
        self.gamma = 0.99
        self.is_training = is_training


        self.game = Game()
        self.replay_buffer = deque(maxlen=200000)
        self.data = self.game.get_result()
        self.point = self.data['point']
        self.coordinate_bucket = self.data['coordinate bucket']
        self.coordinate_balls = self.data['coordinate balls']
        self.number_of_balls = self.data['number of balls']
        self.epsilon = 1
        self.random_count = random.uniform(0, 1) 
        self.epsilon_min = 0.04

    def playing(self, action, bool=False):
            self.game.playing(action, bool, self.is_training)

    def epsilon_greedy(self):  
        if not self.is_training:
            with torch.no_grad():
                result = self.policy_net(self.get_state())
                return result.argmax().item()
               
        if random.random() < self.epsilon:
            action = random.randint(0, 2)
        else: 
            with torch.no_grad():
                
                result = self.policy_net(self.get_state())
                action = result.argmax().item()
            
        self.epsilon = max(self.epsilon_min, self.epsilon - 0.0005)
        return action
                

    def get_state(self):
        state = [
            self.coordinate_bucket / 600.0,         
            self.number_of_balls / 10.0,            
        ]

        balls = sorted(self.coordinate_balls, key=lambda b: b[1], reverse=True)[:3]

        for i in range(3):
            if i < len(balls):
                x, y = balls[i]
                state.append((x - self.coordinate_bucket) / 600.0)  
                state.append(y / 600.0)                             
            else:
                state.append(0.0)
                state.append(0.0)

        state = state[:8]
        while len(state) < 8:
            state.append(0.0)

        return torch.tensor(state, dtype=torch.float32).unsqueeze(0)
        
    def update_data(self):
        self.data = self.game.get_result()
        self.point = self.data['point']
        self.coordinate_bucket = self.data['coordinate bucket']
        self.coordinate_balls = self.data['coordinate balls']
        self.number_of_balls = self.data['number of balls']

    def store_transition(self, state, action, reward, next_state, done):
        self.replay_buffer.append((state, action, reward, next_state, done)) 

    def update_target(self):
        self.target_net.load_state_dict(self.policy_net.state_dict())

    def train_step(self):
        if not self.is_training:
            return 
        
        if self.batch_size > len(self.replay_buffer):
            return

        batch = random.sample(self.replay_buffer, self.batch_size)
        states, actions, rewards, next_states, dones = zip(*batch)

        states = torch.cat(states)

        actions = torch.tensor(actions, dtype=torch.long).unsqueeze(1)

        rewards = torch.tensor(rewards, dtype=torch.float32).unsqueeze(1)

        next_states = torch.cat(next_states)

        dones = torch.tensor(dones, dtype=torch.float32).unsqueeze(1)

        current_q = self.policy_net(states).gather(1, actions)

        with torch.no_grad():
            next_q = self.target_net(next_states).max(1, keepdim=True)[0]

            target_q = rewards + (1 - dones) * self.gamma * next_q

        loss = self.criterion(current_q, target_q)

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
            
        

class NeuralNetwork(nn.Module):
    def __init__(self, layer_size):
        super().__init__()
        self.layers = nn.ModuleList()
        self.activaions = nn.ModuleList()
        for i in range(len(layer_size) - 1):
            self.layers.append(nn.Linear(layer_size[i], layer_size[i+1]))
            if i < len(layer_size) - 2:
                self.activaions.append(nn.ReLU())
            else:
                self.activaions.append(nn.Identity())

        
    def forward(self, X):
        out = X
        for layer, activation in zip(self.layers, self.activaions):
            out = layer(out)
            out = activation(out)

        return out
