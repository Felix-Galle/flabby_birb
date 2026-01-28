import pygame as pyg
from entities import *
from assets import Assets
from ui_elements import *
import logging

logging.basicConfig(filename="./logs/game.log", level=logging.DEBUG, format='%(asctime)s [%(levelname)s/%(filename)s] >>> %(message)s')

class Main:
    def __init__(self, width=800, height=600):
        pyg.init()
        self.screen = pyg.display.set_mode((width, height))
        pyg.display.set_caption("Flabby Birb 3000")
        self.clock = pyg.time.Clock()
        self.entities = []
        self.quit = False
        self.running = True # Gameloop
        self.paused = False
        self.direction = 1  # 1 for left, -1 for right, 0 for no movement
        self.birb = Birb(100, 300)# There's only one birb, so we can keep it as an attribute.
        #self.entities.append(self.birb) # Add birb to entities list, to allow for collisions.
        self.num_jumps = 0
        logging.info(f"Game initialized with screen size {width}x{height}, birb at ({self.birb.x}, {self.birb.y})")
        self.energy_label = Label(10, 10, color=(0,0,0), text= "Energy Levels")
        self.energy_bar = ProgressBar(110, 10, 200, 20, max_value=420, color=(0, 255, 0), bg_color=(100, 100, 100))
        self.beverage_timer = 0 # Will count upwards.
        
    def create_pipes(self):
        for i in range(25):
            pipe = Pipe(400 + i * 200, 0)
            self.entities.append(pipe)
        logging.info(f"Created {len(self.entities) - 1} pipes")  # -1 for birb$
    
    def create_beverage(self):
        x = random.randint(10, 700)
        beverage = Beverage(x, 0)
        self.entities.append(beverage)
        logging.info(f"Created beverage at {beverage.rect.x, beverage.rect.y}")


    def run(self):
        logging.info("Game loop started")
        while self.running:
            # EVENT HANDLING STAGE/BIT
            for event in pyg.event.get():
                if event.type == pyg.QUIT:
                    logging.info("Quit event received")
                    self.running = False
                if event.type == pyg.KEYDOWN:
                    if event.key == pyg.K_ESCAPE:
                        logging.info("Escape key pressed, quitting")
                        self.running = False
                    elif event.key == pyg.K_p:
                        self.paused = not self.paused
                        logging.info(f"Pause toggled: {self.paused}")
                    elif event.key in (pyg.K_UP, pyg.K_w, pyg.K_z, pyg.K_SPACE):
                        self.num_jumps += 1
                        self.birb.jump()
                        logging.debug(f"Jump performed, total jumps: {self.num_jumps}")
                    elif event.key in (pyg.K_RIGHT, pyg.K_d):
                        self.direction = 1
                        logging.debug("Direction set to right")
                    elif event.key in (pyg.K_LEFT, pyg.K_a, pyg.K_q):
                        self.direction = -1
                        logging.debug("Direction set to left")
                    
            keys = pyg.key.get_pressed()
            if keys[pyg.K_LCTRL] and keys[pyg.K_LSHIFT] and keys[pyg.K_p] and keys[pyg.K_m]:
                logging.info("Key combo ctrl+shift+p+m pressed, cheat activated")
            
            if not self.paused:
                self.birb.fall()
                # COLLISIONS STAGE/BIT
                for entity in self.entities:
                    if entity.collide(self.birb):
                        print("Collision detected!")
                        if entity.type == THUNG_TYPE.BEVERAGE:
                            self.birb.energy += 20
                            self.entities.remove(entity)
                            continue
                        self.running = False  # End the game on collision
                
                for entity in self.entities:
                    if entity.type == THUNG_TYPE.PIPE:
                        if self.direction == 1:
                            entity.move(-1, 0) # Move pipe -1 in x direction
                        elif self.direction == -1:
                            entity.move(1, 0)
                        else: 
                            pass
                    if entity.type == THUNG_TYPE.BEVERAGE:
                        if self.direction == 1:
                            entity.move(-1,1)
                        elif self.direction == -1:
                            entity.move(1, 1)
                            
            # BEVERAGE STUFF STAGE/BIT
            
            if self.beverage_timer == 0:
                self.create_beverage()
                self.beverage_timer += 1
            elif self.beverage_timer == 29:
                self.beverage_timer += -29 # I HATE YOU  - anakin skywalker, mustafa
            else:
                self.beverage_timer += 1
            print(self.beverage_timer)
            
             
             
            # DRAWING STAGE/BIT
                   
            self.screen.fill("#87CEEB")  # Sky blue background
            
            

            for entity in self.entities:
                if entity.type == THUNG_TYPE.PLAYER:
                    continue  # Birb is drawn separately
                elif entity.type == THUNG_TYPE.BEVERAGE:
                    entity.draw(self.screen) # Separating
                else:
                    entity.draw(self.screen)
            self.birb.draw(self.screen, self.direction, self.num_jumps)
            
            #Update & Draw UI Elements
            
            self.energy_bar.set_value(self.birb.energy)
            self.energy_bar.draw(self.screen)
            self.energy_label.draw(self.screen)
            
            pyg.display.flip()
            self.clock.tick(60) # Sets the FPS

        logging.info("Game loop ended")
        #pyg.quit()
        
if __name__ == "__main__":
    logging.info("Starting Flabby Birb 3000")
    game = Main()
    game.create_pipes()
    import time
    time.sleep(1)  # Give a second to read the log before starting
    game.run()
    
