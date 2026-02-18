import serial
import struct
from typing import Tuple
from enum import Enum
from time import sleep

# Serial Protocol Command IDs -------------
START_BYTE = 0xAA
WRITE_CNT_PER_LOOP = 0x01
WRITE_PWM = 0x02
READ_COUNT = 0x03
READ_CNT_PER_LOOP = 0x04
READ_TARGET_CNT_PER_LOOP = 0x05
SET_CPR = 0x07
GET_CPR = 0x08
SET_KP = 0x09
GET_KP = 0x0A
SET_KI = 0x0B
GET_KI = 0x0C
SET_KD = 0x0D
GET_KD = 0x0E
SET_RDIR = 0x0F
GET_RDIR = 0x10
SET_KO = 0x11
GET_KO = 0x12
SET_PID_MODE = 0x15
GET_PID_MODE = 0x16
SET_CMD_TIMEOUT = 0x17
GET_CMD_TIMEOUT = 0x18
SET_I2C_ADDR = 0x19
GET_I2C_ADDR = 0x1A
RESET = 0x1B
READ_MOTOR_DATA = 0x2A
CLEAR = 0x2C,
GET_NUM_OF_MOTORS = 0x2D
#---------------------------------------------



class EPMCSerialClient:
    def __init__(self):
        self.ser: serial.Serial | None = None

    def connect(self, port, baud=115200, timeOut=0.1):
        self.ser = serial.Serial(port, baud, timeout=timeOut)
        sleep(0.1)
        self.ser.reset_input_buffer()
        self.ser.reset_output_buffer()
    
    def disconnect(self):
        if self.ser.is_open:
            self.ser.close()

    #------------------------------------------------------------------------
    def _flush_rx(self):
        """Flush any unread bytes in RX buffer"""
        if self.ser is None:
            return
        try:
            self.ser.reset_input_buffer()
        except serial.SerialException:
            pass


    def _flush_tx(self):
        """Flush TX buffer"""
        if self.ser is None:
            return
        try:
            self.ser.reset_output_buffer()
        except serial.SerialException:
            pass

    def send(self, cmd: int, arg1: int = 0, arg2: int = 0, arg3: int = 0, arg4: int = 0):
        if self.ser is None:
            raise RuntimeError("Serial port is not connected")
        
        send_str = str(cmd)+" "+str(arg1)+" "+str(arg2)+" "+str(arg3)+" "+str(arg4)+"\r"
        self._flush_rx()
        self.ser.write(send_str.encode())

    def recv(self, cmd, arg1: int = 0):
        if self.ser is None:
            raise RuntimeError("Serial port is not connected")
        
        try:
            self.send(cmd, arg1)
            data = self.ser.readline().decode().strip().split(' ')
            return True, int(data[0]), int(data[0]), int(data[0]), int(data[0])
        
        except (serial.SerialTimeoutException,
                serial.SerialException,
                Exception):
            self._flush_rx()
            return False, 0, 0, 0, 0
        
    #---------------------------------------------------------------------
    #         BASIC COMMANDS
    #---------------------------------------------------------------------
    
    def writeCountPerLoop(self, c0: int, c1: int, c2: int, c3: int):
        self.send(WRITE_CNT_PER_LOOP, c0, c1, c2, c3)

    def readCountPerLoop(self):
        success, c0, c1, c2, c3 = self.recv(READ_CNT_PER_LOOP)
        return success, [c0, c1, c2, c3]
    
    def readTargetCountPerLoop(self):
        success, c0, c1, c2, c3 = self.recv(READ_TARGET_CNT_PER_LOOP)
        return success, [c0, c1, c2, c3]
    
    def writePWM(self, p0: int, p1: int, p2: int, p3: int):
        self.send(WRITE_PWM, p0, p1, p2, p3)
    
    def readCount(self):
        success, c0, c1, c2, c3 = self.recv(READ_COUNT)
        return success, [c0, c1, c2, c3]
    
    def setCmdTimeout(self, timeout: int):
        self.send(SET_CMD_TIMEOUT, 0, timeout)
        
    def getCmdTimeout(self):
        success, timeout, _, _, _ = self.recv(GET_CMD_TIMEOUT)
        return success, timeout
    
    def setPidMode(self, mode: int):
        self.send(SET_PID_MODE, 0, mode)
    
    def getPidMode(self):
        success, mode, _, _, _ = self.recv(GET_CMD_TIMEOUT)
        return success, mode
    
    def clearDataBuffer(self):
        success, _, _, _, _ = self.recv(CLEAR)
        return success
    
    #---------------------------------------------------------------------
    #         ADVANCED COMMANDS (USE WITH CAUTION)
    #---------------------------------------------------------------------
    
    def setEncCPR(self, motor_no: int, cpr: int):
        self.send(SET_CPR, motor_no, cpr)
    
    def getEncCPR(self, motor_no: int):
        success, cpr, _, _, _ = self.recv(GET_CPR, motor_no)
        return success, cpr
    
    def setKp(self, motor_no: int, kp: int):
        self.send(SET_KP, motor_no, kp)
    
    def getKp(self, motor_no: int):
        success, kp, _, _, _ = self.recv(GET_KP, motor_no)
        return success, kp
    
    def setKi(self, motor_no: int, ki: int):
        self.send(SET_KI, motor_no, ki)
    
    def getKi(self, motor_no: int):
        success, ki, _, _, _ = self.recv(GET_KI, motor_no)
        return success, ki
    
    def setKd(self, motor_no: int, kd: int):
        self.send(SET_KD, motor_no, kd)
    
    def getKd(self, motor_no: int):
        success, kd, _, _, _ = self.recv(GET_KD, motor_no)
        return success, kd
    
    def setKo(self, motor_no: int, ko: int):
        self.send(SET_KO, motor_no, ko)
    
    def getKo(self, motor_no: int):
        success, ko, _, _, _ = self.recv(GET_KO, motor_no)
        return success, ko
    
    def setRdir(self, motor_no: int, rdir: int):
        self.send(SET_RDIR, motor_no, rdir)
    
    def getRdir(self, motor_no):
        success, rdir, _, _, _ = self.recv(GET_RDIR, motor_no)
        return success, rdir
    
    def setI2cAddress(self, i2cAddress: int):
        self.send(SET_I2C_ADDR, 0, i2cAddress)
    
    def getI2cAddress(self):
        success, i2cAddress, _, _, _ = self.recv(GET_I2C_ADDR)
        return success, i2cAddress
    
    def resetAllParams(self):
        success, _, _, _, _ = self.recv(RESET)
        return success