import copy
#USED IN BILL SPLIT PAGE: functions used to extract from API-called texts

possibleWordsForBillTotal = {'total', 'subtotal', 'amount', 'due', 'balance', 'bill', 'charge', 'payment'}
possibleWordsForTax = {"tax", "tip", "gratuity"}

def findBoundaryForWords(listOfText, setOfWords):
    for eachDict in listOfText:
        eachWord = eachDict['text']
        boundingBox = eachDict['bounding_box']
# what I'm trying to do here: '''
# For each word in the list of text, check if it is in the set of words. 
# Since there's such a variety of possible
# structures for a receipt, I will check if the possible word 
# is in each word in the list of text.'''
        for word in setOfWords:
            if word in eachWord.lower():
                targetY1 = boundingBox['y1']
                targetY2 = boundingBox['y2']
                return (targetY1, targetY2)

def findDollarAmount(targetTuple, listOfText):
    marginOfError = 15
    targetY1, targetY2 = targetTuple
    dollarAmount = None
    for eachDict in listOfText:
        eachWord = eachDict['text']
        boundingBox = eachDict['bounding_box']
        if (eachWord.startswith('$') and abs(boundingBox['y1'] - targetY1) <= marginOfError 
            and abs(boundingBox['y2'] - targetY2) <= marginOfError):
            dollarAmount = eachWord
            break

    if dollarAmount is None:
        raise ValueError('No dollar amount found next to the total')

    dollarSignIndex = dollarAmount.find('$')
    if dollarSignIndex != -1:
        dollarAmount = float(dollarAmount[dollarSignIndex + 1:])
    return dollarAmount

#recognize that: a line item corresponding to a list of foods often contain the $ symbol.
#To know that a text is on the same line, recognize that they will have the same y1/y2 values.

def consolidateTexts(listOfText, marginOfError):
    lines = [] 
    for item in listOfText:
        word = item['text']
        boundingBox = item['bounding_box']
        y1, y2 = boundingBox['y1'], boundingBox['y2']

        foundLine = False
        for line in lines:
            lineY1Coordinate = line['y1']
            lineY2Coordinate = line['y2']
            if ((abs(lineY1Coordinate - y1) <= marginOfError) or 
                (abs(lineY2Coordinate - y2) <= marginOfError)):
                line['texts'].append(word)
                line['y1'] = min(lineY1Coordinate, y1) #make range more precise
                line['y2'] = max(lineY2Coordinate, y2) #make range more precise
                foundLine = True
                break #leave the for loop since we found matching line

        if not foundLine:
            lines.append({'texts': [word], 'y1': y1, 'y2': y2})

    consolidatedLines = [' '.join(line['texts']) for line in lines]
    return consolidatedLines

def retrieveDollarValue(texts):
    dollarIndex = texts.find('$')
    if dollarIndex != -1:
        stringVal = texts[dollarIndex + 1:]
        return float(stringVal)
        

def retrieveFoodName(texts):
    dollarIndex = texts.find('$')
    if dollarIndex != -1:
        return texts[:dollarIndex].strip()


def turnTextToDict(listOfText): # turns ocr data into a dictionary mapping items to price
    lineItems = consolidateTexts(listOfText, 10) ##take only the texts, not the bounding boxes
    foodItems = []
    for line in lineItems:
        if '$' in line:
            foodItems.append(line)
    foodItemToPrice = dict()
    for texts in foodItems:
        dollarValue = retrieveDollarValue(texts)
        foodName = retrieveFoodName(texts)
        foodItemToPrice[foodName] = dollarValue
    
    possibleWordsForBillTotal = {'total', 'subtotal', 'amount', 'due', 
                                 'balance', 'bill', 'charge', 'payment'}
    possibleWordsForTax = {"tax", "tip", "gratuity"}
    finalDict = copy.deepcopy(foodItemToPrice)
    for item in finalDict:
        if any(word in item.lower() for word in possibleWordsForBillTotal) or \
           any(word in item.lower() for word in possibleWordsForTax):
            foodItemToPrice.pop(item)

    return foodItemToPrice

def calculateBillAmount(listOfText):
    targetTuple = findBoundaryForWords(listOfText, possibleWordsForBillTotal)
    if targetTuple is None:
        raise ValueError('No total line found on the receipt')
    dollarAmount = findDollarAmount(targetTuple, listOfText)
    return dollarAmount

#Strategy: 
#words like "total", "subtotal", "amount", "due" can be used to find the total amount
#words like "tax", "tip" can be used to find the tax amount
# for those words, call for any other dicts with the bounding box y1 and y2  
# in <= 5 pixels of the words
