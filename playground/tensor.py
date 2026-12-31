import torch

"""x = torch.tensor([[10.0,20.0],
                [30.0,40.0]],dtype=torch.float32)

weight_1 = torch.zeros(2,2)

biases_1 = torch.tensor([0.1,-0.1])"""

"""x = torch.tensor([
    [1,2],
    [3,4]
],dtype=torch.float32)

w_1 = torch.zeros(2,2)
b_1 = torch.tensor([1,1])
"""

#w_2 = torch.randn(2,2)
#w_3 = torch.rand(2,2)
#w_4 = torch.randint(1,10,(2,2))


#result = x @ w_1 + b_1
#print(result)
#print(result.shape)

#print(w_2)
#print(w_3)
#print(w_4)


"""weight = torch.tensor(1.0, requires_grad=True)
prediction = 2 * weight
loss = (prediction - 4) ** 2
loss.backward()

gradient = weight.grad.item()
new_weight = weight.item() - 0.1 * gradient
new_prediction = 2 * new_weight

print(f"Gradient: {gradient:.1f}")
print(f"Prediction before: {prediction.item():.1f}")
print(f"Prediction after: {new_prediction:.1f}")




x={{ "name" : "monark" , "age":21 }}"""


import torch.nn as nn

# class AIDetector(nn.Module):

#     def __init__(self, input_size):
#         super().__init__()

#         self.network = nn.Sequential(
#             nn.Linear(input_size, 128),
#             nn.ReLU(),
#             nn.Dropout(0.3),

#             nn.Linear(128, 64),
#             nn.ReLU(),

#             nn.Linear(64, 1)
#         )

#     def forward(self, x):
#         return self.network(x)

class Dog:
    def __init__(self,name,color):
        self.name = name
        self.color = color

    def info(self):
        print(f"{self.name} has the color {self.color}")
    
dog_1 = Dog("Luna","Black")
dog_2 = Dog("Reyna","white")

dog_1.info()
dog_2.info()
