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

channel = 0 #imu channel
positions_dict = {"open": 100, "close": 255, "rest": 200}
speed = 40 # recomend putting speed inbetween 3 and 40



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
    
minDegrees = 0
# 255 is max for claw
maxDegrees = 255

def send_duty(duty: float, channel: int):
    pca.channels[channel].duty_cycle = duty
    # Tested with and without time.sleep
    # Works fine either way on a small servo
    # Still need to test on the claw
    # Worried about potential small errors
    #time.sleep(0.001)
    

def execute_claw(degrees: float, channel: int, current_degrees: float = None, speed: int = None):
    
    if not (minDegrees <= degrees <= maxDegrees):
        print(f"out of range ({minDegrees}-{maxDegrees})")
        return current_degrees
    else:
        new_duty = degrees_to_duty(degrees)
        if(current_degrees is not None and speed is not None):
            current_duty = degrees_to_duty(current_degrees)
            
            if current_duty > new_duty:
                for i in range(current_duty, new_duty, -speed):
                    send_duty(i, channel)
                send_duty(new_duty, channel)
                return degrees
            
            elif current_duty < new_duty:
                for i in range(current_duty, new_duty, speed):
                    send_duty(i, channel)
                    
                send_duty(new_duty, channel)
                return degrees
            else:
                print("no change in degrees")
                return current_degrees
        else:
            send_duty(new_duty, channel)
            return degrees

current_degrees = None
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
            try:
                degrees = float(degrees_string)
            except ValueError:
                print("Invalid input. Please enter a number or 'o', 'c', or 'r'.")
                continue
       
        print("degrees: "+str(degrees))
        current_degrees = execute_claw(degrees, channel, current_degrees, speed)

except KeyboardInterrupt:
    # reset claw to rest position
    execute_claw(positions_dict["rest"], channel)
    time.sleep(0.5)
