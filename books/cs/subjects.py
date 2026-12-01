# (key, word, prompt subject)
S = [
 ('duck','Duck',None),('cat','Cat','a cute sitting kitten'),('dog','Dog','a cute sitting puppy'),('cow','Cow','a cute baby cow'),
 ('pig','Pig','a cute little pig'),('horse','Horse','a cute baby horse'),('sheep','Sheep','a cute fluffy sheep'),
 ('chicken','Chicken','a cute round chicken'),('bunny','Bunny','a cute sitting bunny'),('fish','Fish','a cute round fish'),
 ('bird','Bird','a cute little bird'),('frog','Frog','a cute sitting frog'),('bear','Bear','a cute baby bear sitting'),
 ('elephant','Elephant','a cute baby elephant'),('lion','Lion','a cute baby lion with a round mane'),
 ('bus','Bus',None),('car','Car','a cute small car, side view'),('truck','Truck','a cute dump truck, side view'),
 ('train','Train','a cute toy train engine, side view'),('airplane','Airplane','a cute small airplane, side view'),
 ('boat','Boat','a cute sailboat on small waves'),('bike','Bike','a simple bicycle, side view'),
 ('tractor','Tractor','a cute farm tractor, side view'),('firetruck','Fire Truck','a cute fire truck, side view'),
 ('helicopter','Helicopter','a cute helicopter, side view'),
 ('apple','Apple',None),('banana','Banana','a cute banana'),('carrot','Carrot','a cute carrot with leaves'),
 ('strawberry','Strawberry','a cute strawberry'),('pear','Pear','a cute pear with a leaf'),('cookie','Cookie','a round cookie with chocolate chips'),
 ('icecream','Ice Cream','an ice cream cone with two scoops'),('cupcake','Cupcake','a cupcake with frosting and a cherry'),
 ('pizza','Pizza','a slice of pizza'),('grapes','Grapes','a bunch of grapes with a leaf'),
 ('ball','Ball','a big striped beach ball'),('teddy','Teddy Bear','a cute teddy bear toy sitting'),('blocks','Blocks','three stacked toy blocks'),
 ('kite','Kite','a diamond kite with a bow tail'),('drum','Drum','a toy drum with two drumsticks'),('balloon','Balloon','three party balloons with strings'),
 ('robot','Robot','a cute simple toy robot'),('top','Top','a toy spinning top'),('rockinghorse','Rocking Horse','a toy rocking horse'),
 ('yoyo','Yo-Yo','a toy yo-yo on a string'),
 ('cup','Cup','a cup with a handle'),('shoe','Shoe','a sneaker shoe, side view'),('hat','Hat','a sun hat with a bow'),
 ('chair','Chair','a simple wooden chair'),('house','House','a small house with a door, two windows and a chimney'),
]
def prompt(subj):
    return (f"simple black outline drawing of {subj} for a toddler coloring book, thick even black lines, every area left empty white "
            f"for coloring, plain white paper background with nothing else, no frame, no border, no gray, no shadow, no text, "
            f"very few details, centered, whole object visible")
TODO = [s for s in S if s[2]]
