#! /usr/bin/python3
import random

def baseballGame():
    print('BaseBall.py __name__ is set to:', __name__) 
    print('OK, Let\'s Start Baseball Game by 3characters'); 
    print('Step 1: Generate a 3-character string within the range [0-9, a-z], and then store that 3-character string.'); 
    char3=[]; print (len(char3)); 
    
    while len(char3) < 3:
        irand = random.randint(55,90); 
        if irand < 65: 
            irand -= 7          # get a nuber between 0-9
        else: 
            irand +=32          # get a number between a-z
        character = chr(irand)
        if character not in char3:
            char3.insert(len(char3), character)

    print('Three hidden characters have been saved. Try to find them as quickly as possible.') 
    print('Enter three characters from the given range, and try to figure it out using the hint.') 
    tcnt = 20 
        
    while tcnt > 0:
        tcnt -= 1 
        print('Press any key, then press Enter. Input key is ', end=':')

        inchr = input(); strike = 0; ball = 0; 
            
        if len(inchr) == 3: 
            print('Three characters have been entered. Now, the entered characters will be analyzed.',end=' => ') 
        else: 
            print('This is not a 3-character code. The attempt count has been deducted. Please enter it again.') 
            continue

        inchl = list(inchr); 
        ball = inchl.count(char3[0]); ball += inchl.count(char3[1]); ball += inchl.count(char3[2]); 
            
        for id in range(0,3): 
            if(char3[id] == inchl[id]): 
                strike += 1; ball -=1; 
        print (f'Number of Attempts: {20-tcnt} Input: {inchr} => Result: {strike} Strike {ball} Ball') 
        if strike == 3: 
            break

    if strike == 3: 
        print('[ !!!!! congratulations !!!!! you got all three letters right. ]') 
    else: 
        print('[ !!!!! that\'s too bad. !!!!! you failed the challenge. try again. ]') 
        print(f'the correct answer is {char3}.') 
                    
                    
if __name__ == '__main__':
    baseballGame()