#USED IN BILL SPLIT PAGE: miscellaneous functions and classes

class Food():
    def __init__(self, foodName, amount, price):
        self.foodName = foodName
        self.amount = amount
        self.price = price
    
    def __repr__(self):
        return f'Food Item: {self.foodName}, Food Price: {self.price}'
    
    def changeFoodPriceImmutable(self, newPrice):
        return Food(self.foodName, self.amount, newPrice)

def splitEqually(billAmount, taxAndTip, numPeople):
    # taxAndTip is a percent, e.g. 10 for 10%
    return round(billAmount * (1 + taxAndTip / 100) / numPeople, 2)

def calcByFoodItem(dictOfFoodItemToUser, taxAndTip):
    # taxAndTip is a percent, e.g. 10 for 10%
    newDict: dict[str, float] = {}
    for food, users in dictOfFoodItemToUser.items():
        # skip foods with no assigned users
        if not users:
            continue

        realPrice = food.price * (1 + taxAndTip / 100)
        pricePerPerson = realPrice / len(users)
        for user in users:
            newDict[user] = newDict.get(user, 0) + pricePerPerson

    # round each share to the cent
    for user in newDict:
        newDict[user] = round(newDict[user], 2)
    return newDict
