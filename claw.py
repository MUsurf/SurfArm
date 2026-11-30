# imports:
import busio
import board
import adafruit_pca9685 as PCA9685
import time

 
i2c = busio.I2C(board.SCL, board.SDA)
pca = PCA9685.PCA9685(i2c, address=0x41)

time.sleep(0.1)

pca.frequency = 200 # hz
actual_frequency = 212.8
#imu channel
channel = 0
positions_dict = {"open": 100, "close": 255, "rest": 200}



def us_to_duty(us : float):
    global actual_frequency
    duty_cycle = us/(1000000/actual_frequency)
    return int(duty_cycle * 65535)


# 0 degrees = 500 us
#360 degrees = 2500 us
def degrees_to_us(degrees: float):
     us = 500.0
     us += 2000/360 * degrees
     return us
     
def degrees_to_duty(degrees: float):
    return us_to_duty(degrees_to_us(degrees))
    
minDuty = degrees_to_duty(0)
# 255 is max for claw
maxDuty = degrees_to_duty(255)

def execute_claw(degrees: float, channel: int, current_degrees: float = None, speed: float = 5):
    new_duty = degrees_to_duty(degrees)
    if minDuty > new_duty or new_duty > maxDuty:
        print("out of range")
    else:
        if(current_degrees is not None):
            current_duty = degrees_to_duty(current_degrees)
            print("duty_diff: "+str(current_duty - new_duty))
            if current_duty > new_duty:
                print("current_duty > new_duty")
                print("current_duty: "+str(current_duty))
                print("new_duty: "+str(new_duty))
                for i in range(current_duty, new_duty, -speed):
                    pca.channels[channel].duty_cycle = i
                    time.sleep(0.001)
                pca.channels[channel].duty_cycle = new_duty
                time.sleep(0.001)
            elif current_duty < new_duty:
                print("current_duty < new_duty")
                print("current_duty: "+str(current_duty))
                print("new_duty: "+str(new_duty))
                for i in range(current_duty, new_duty, speed):
                    pca.channels[channel].duty_cycle = i
                    time.sleep(0.001)
                pca.channels[channel].duty_cycle = new_duty
                time.sleep(0.001)
            else:
                print("no change in degrees")
                return
        else:
            pca.channels[channel].duty_cycle = new_duty


try:
    execute_claw(positions_dict["rest"], channel)
    current_degrees = positions_dict["rest"]
    while True:
        time.sleep(0.1)
        degrees_string = input("Enter rotation degrees:")
        if degrees_string == "o" or degrees_string == "open":
            degrees = positions_dict["open"]
        elif degrees_string == "c" or degrees_string == "close":
            degrees = positions_dict["close"]
        elif degrees_string == "r" or degrees_string == "rest":
            degrees = positions_dict["rest"]
        else:
            degrees = float(degrees_string)
       
        duty = degrees_to_duty(degrees)
        print("duty0: "+str(duty))
        print("degrees: "+str(degrees))
        if minDuty > duty or duty > maxDuty:
            print("out of range")
        else:
            execute_claw(degrees, channel, current_degrees, speed=15)
            current_degrees = degrees

except KeyboardInterrupt:
    # reset claw to rest position
    execute_claw(positions_dict["rest"], channel)
    time.sleep(1.0)
