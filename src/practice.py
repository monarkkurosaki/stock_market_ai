# class Human:
#     def __init__(self,name,height):
#         self.name = name
#         self.height = height
    
#     def features(self):
#         return self.name, self.height

#     def print(self):
#         print(f"Name is {self.name}, and the height is {self.height}")

# x = Human("Ram",12)
# x.print()


# class Car:
#     def __init__(self,name,year):
#         self.name = name;
#         self.year = year;
    
#     def features(self):
#         return self.name, self.year;

#     def print(self):
#         print(f"Name of car is {self.name}, and the year is {self.year}");

# car1 = Car("Rolls",2012);
# car2 = Car("BMW",2010);

# car1.print();
# car2.print();

# cars = ["BMW","Rolls","Mercedes","Toyota","Ferrari"]

# for car in cars:
#     print(car)

# print(len(cars))
# print(dir(cars))

# cars = {"BMW","Toyota","Rolls","Ferrari"}

# print(cars)

# cars = ("BMW","Toyota","Rolls","Ferrari","BMW")

# print(cars)

dog = {
    "name":"luna",
    "color":"black",
    "age":2,
    "weight":12,
}

# for keys in dog.keys():
#     print(key)

# for values in dog.values():
#     print(value)

for keys,values in dog.items():
    print(keys,":",values)