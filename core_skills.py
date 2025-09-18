import random
# print("he",help(random.random()))
rand_list = []
print("here is rand_list", rand_list)


for i in range(20):
    rand_list.append(random.randint(1, 100))
print("here is rand_list", rand_list)
list_comprehension_below_10 = [num for num in rand_list if num < 10] 

print("list_comprehension_below_10", list_comprehension_below_10)
