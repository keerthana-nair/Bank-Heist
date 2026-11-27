import pygame
#Button class code
class Button:
    def __init__(self, text, location, width, height):
        self.rect= pygame.Rect(location[0], location[1], width, height)
        self.text= text
        self.isClicked= False

        self.font= pygame.font.SysFont("arial", 24)
        self.colour= (255, 221, 87) # this gives the gold colour seen in the GUI Design
        self.text_colour= (0, 0, 0) # black text

    def draw(self, surface):
        #first draw the rectangle for the button
        pygame.draw.rect(surface, self.colour, self.rect, border_radius= 12)
        #draw the text on top of the rectangle
        text_surface= self.font.render(self.text, True, self.text_colour)
        text_rect = text_surface.get_rect(center= self.rect.center) # centres the text
        surface.blit(text_surface, text_rect)

    def checkifClicked(self, events):
        self.isClicked= False
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.rect.collidepoint(event.pos):
                    self.isClicked= True
        #this is then used in the screen classes to check if the button has been clicked
        return self.isClicked