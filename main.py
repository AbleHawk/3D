import math
#test
from direct.showbase.ShowBase import ShowBase
from panda3d.core import *
from direct.actor.Actor import Actor
from math import *
from random import *


class Game(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        self.cTrav = CollisionTraverser('traverser name')
        self.pusher = CollisionHandlerPusher()

        self.road = self.loader.loadModel("road/road.obj")
        self.road.reparentTo(self.render)

        textur = self.loader.loadTexture("road/x94rs88r.jpg")
        self.road.setTexture(textur)

        self.road.setPos(0,0,-4)
        self.road.setScale(100,0.01,100)
        self.road.setHpr(0,90,0)

        self.pandaActor = Actor("models/panda-model",
                                {"walk": "models/panda-walk4"})

        self.pandaActor.setScale(0.005, 0.005, 0.005)
        self.pandaActor.setPos(0, 400, -5)
        self.pandaActor.setScale(.01)
        self.pandaActor.setHpr(180, 0, 0)
        self.pandaActor.reparentTo(self.render)
        self.pandaActor.loop("walk")
        self.setup_model_collision(self.pandaActor, CollisionBox(Point3(4, 4, 300), 350, 600, 300))

        self.move_speed = 55.5  #
        self.boost_speed = 1
        self.turn_speed = 100 #
        self.key_map = {"forward": False, "left": False, "right": False, "backward": False}

        self.accept("w", self.update_key_map, ["forward", True])
        self.accept("w-up", self.update_key_map, ["forward", False])

        self.accept("a", self.update_key_map, ["left", True])
        self.accept("a-up", self.update_key_map, ["left", False])

        self.accept("s", self.update_key_map, ["backward", True])
        self.accept("s-up", self.update_key_map, ["backward", False])

        self.accept("d", self.update_key_map, ["right", True])
        self.accept("d-up", self.update_key_map, ["right", False])

        self.accept("q", self.boost, [3])
        self.accept("q-up", self.boost, [1])

        self.taskMgr.add(self.update, "update")

        model_array = self.load_model_arry("model_array.txt")
        self.load_model(model_array)


        self.mouse_sensitive = .5
        self.angele_h = 0
        self.angele_p = 0
        self.prev_mouse_pos = None
        self.disableMouse()
        self.accept("mouse1",self.on_mouse_click)

        self.taskMgr.add(self.update_mouse,'update_mouse')


        self.is_jump = False
        self.jump_height = 27.5
        self.velocity_speed = 0
        self.gravity = 9.8

        self.accept("space", self.jump)

        self.npc_data = []
        self.num_npc = randint(1,1000)
        for i in range(self.num_npc):
            npc = self.loader.loadModel("LowPolyAnimal.obj")
            npc_textur = self.loader.loadTexture("TextureDiff3.png")
            npc.set_texture(npc_textur)
            npc.reparentTo(self.render)
            npc.setScale(2)

            direction = Point3(uniform(0, 100), uniform(0, 100), 0)
            direction.normalize()
            npc.setHpr(0, 90, 0)
            start_pas = Point3(uniform(-100, 1000), uniform(-100, 1000), 0)
            npc.setPos(start_pas)

            self.npc_data.append({
                "npc":npc,
                "direction":direction
            })
        self.taskMgr.add(self.npc_move,"npc_move")

        self.blocks_count = 20
        self.blocks = []

        self.block = self.loader.loadModel("Minecraft _Diamond_Block.fbx")
        self.block.reparentTo(self.render)

        textur = self.loader.loadTexture("diamond-minecraft-2.png")
        self.block.setTexture(textur)

        self.block.setPos(750, 0, 30)
        self.block.setX(750)
        self.block.setY(0)
        self.block.setZ(30)
        self.prevblockX = self.block.getX()
        self.prevblockY = self.block.getY()
        self.prevblockZ = self.block.getZ()
        self.block.setScale(.03)
        self.setup_model_collision(self.block, CollisionBox(Point3(4, 4, 4.5), 35, 60, 30))
        self.blocks.append(self.block)
        for i in range(self.blocks_count-1):
            self.block = self.loader.loadModel("Minecraft _Diamond_Block.fbx")
            self.block.reparentTo(self.render)

            textur = self.loader.loadTexture("diamond-minecraft-2.png")
            self.block.setTexture(textur)
            self.block.setX(randint(self.prevblockX-100,self.prevblockX))
            self.block.setY(randint(self.prevblockY-100,self.prevblockY))
            self.block.setZ(randint(self.prevblockZ,self.prevblockZ + 30))
            self.prevblockX = self.block.getX()
            self.prevblockY = self.block.getY()
            self.prevblockZ = self.block.getZ()
            self.block.setScale(.03)
            self.blocks.append(self.block)
            self.setup_model_collision(self.block, CollisionBox(Point3(4, 4, 4.5), 35, 60, 30))

            self.blocks.append(self.block)

            i += 1
        self.add_collision_mesh(self.block)




    def boost(self,x):
        self.boost_speed = x
    def load_model_arry(self,filename):
        with open(filename,"r") as file:
            lines = file.readlines()
            model_array = [list(map(int, line.split())) for line in lines]
            return model_array
    def load_model(self,array):
        model_map = {
            0: None,  # Nothing
            1: "home/Building/house2.obj",
            2: "home/BuildingTest/building.obj",
            3: "home/cinema/BusinessBuilding_CinemaC.fbx",
            4: "home/Ghostbusters/GhostbustersBuilding.obj",
            5: "home/Newfolder/build2.obj",
            6: "home/PublicBuilding_CityHallC/PublicBuilding_CityHallC.obj",
            7: "home/restaurant/BusinessBuilding_RestaurantC.obj",
            9: "home/villa/villa.fbx"
        }

        for row_index, row in enumerate(array):
            for col_index, value in enumerate(row):
                model_path = model_map.get(value)
                if model_path is not  None:
                    model = self.loader.loadModel(model_path)
                    model.reparentTo(self.render)
                    model.setPos(col_index * 100, row_index * -100, 0)
                    if value == 1:
                        model.setHpr(90, 90, 0)
                    elif value == 2:
                        model.setHpr(90, 90, 0)
                        model.setZ(-25)
                        model.setScale(5)
                        tower_texure = self.loader.loadTexture("home/Building/house2.png")
                        model.setTexture(tower_texure)
                    elif value == 3:
                        model.setHpr(90, 90, 90)

                        model.setScale(0.1)
                        tree_texture = self.loader.loadTexture(
                            'home/cinema/Texture_buildings1_256.png')  # Use the same texture for tree
                        model.setTexture(tree_texture, 1)  # Set texture on tree model
                    elif value == 4:  # For Tree
                        model.setHpr(90, 90, 0)  # Rotate the model 90 degrees
                        model.setScale(0.5)  # Set scale for tree
                        tree_texture = self.loader.loadTexture(
                            'home/Ghostbusters/GhostbustersBuilding.png')  # Use the same texture for tree
                        model.setTexture(tree_texture, 1)  # Set texture on tree model
                    elif value == 6:  # For Tree
                        model.setHpr(90, 90, 90)  # Rotate the model 90 degrees
                        model.setScale(10)  # Set scale for tree
                        tree_texture = self.loader.loadTexture(
                            'home/PublicBuilding_CityHallC/Texture_buildings2_256.png')
                        model.setTexture(tree_texture, 1)
                    elif value == 7:  # For Tree
                        model.setHpr(90, 90, -90)  # Rotate the model 90 degrees
                        model.setScale(10)  # Set scale for tree
                        tree_texture = self.loader.loadTexture(
                            'home/restaurant/Texture_buildings1_256.png')  # Use the same texture for tree
                        model.setTexture(tree_texture, 1)
                    elif value == 8:  # For Tree
                        model.setHpr(90, 90, 0)  # Rotate the model 90 degrees
                        model.setScale(10)  # Set scale for tree
                        model.setZ(-30)
                        tree_texture = self.loader.loadTexture(
                            'home/SmallModern/modernbuilding.png')  # Use the same texture for tree
                        model.setTexture(tree_texture, 1)
                    elif value == 9:  # For Tree
                        model.setHpr(90, 90, 0)  # Rotate the model 90 degrees
                        model.setScale(0.1)  # Set scale for tree
                        tree_texture = self.loader.loadTexture('home/villa/TEXTURE_multicolor.png')  # Use the same texture for tree
                        model.setTexture(tree_texture, 1)
    def update_key_map(self, key, value):
        self.key_map[key] = value
    def update(self, task):
        dt = globalClock.getDt()

        # Move the panda based on key inputs
        if self.key_map["forward"]:
            self.pandaActor.setY(self.pandaActor, -self.move_speed * self.boost_speed)
        if self.key_map["backward"]:
            self.pandaActor.setY(self.pandaActor, self.move_speed * self.boost_speed)
        if self.key_map["left"]:
            self.pandaActor.setH(self.pandaActor.getH() + self.turn_speed * dt * self.boost_speed)
        if self.key_map["right"]:
            self.pandaActor.setH(self.pandaActor.getH() - self.turn_speed * dt * self.boost_speed)


        if self.is_jump:
            self.pandaActor.setZ(self.pandaActor.getZ() + self.velocity_speed * dt)
            self.velocity_speed -=self.gravity *dt
            for block in  self.blocks:

                if self.check_collision(self.pandaActor,block):
                    self.is_jump = False
                    self.pandaActor.setPos(block.getPos()+Vec3(0,0,2.6))

            if self.pandaActor.getZ()<=-3:
                self.is_jump = False
                self.pandaActor.setZ(-3)


        # Update camera to follow the panda

        return task.cont
    def on_mouse_click(self):
        self.prev_mouse_pos = self.win.getPointer(0)
    def update_mouse(self,task):
        if self.prev_mouse_pos is not None:
            current_mouse_pos = self.win.getPointer(0)
            delta_x = current_mouse_pos.getX() - self.prev_mouse_pos.getX()
            delta_y = current_mouse_pos.getY() - self.prev_mouse_pos.getY()

            self.angele_h += delta_x*self.mouse_sensitive
            self.angele_p += delta_y*self.mouse_sensitive
            self.angele_p = max(0,min(90,self.angele_p))

            self.prev_mouse_pos = current_mouse_pos

        radius = 50
        cam_x = self.pandaActor.getX() + radius * sin(self.angele_h*(3.14/180))
        cam_y = self.pandaActor.getY() + radius * cos(self.angele_h*(3.14/180))
        cam_z = self.pandaActor.getZ() + self.angele_p

        self.camera.setPos(cam_x,cam_y,cam_z)
        self.camera.lookAt(self.pandaActor.getPos())

        return task.cont
    def jump(self):
        if not self.is_jump:
            self.is_jump = True
            self.velocity_speed = self.jump_height
    def npc_move(self,task):
        for data in self.npc_data:
            npc = data["npc"]
            direction = data['direction']

            speed = .1

            current_pos = npc.getPos()
            new_pos = current_pos + direction * speed
            npc.setPos(new_pos)

            headin = math.degrees(math.atan2(direction.getY(),direction.getX()))
            npc.setHpr(90,90,headin)
            if random() < .005:
                new_d = Point3(uniform(-1,1),uniform(-1,1),0)
                new_d.normalize()
                data["direction"] = new_d

        return task.cont
    def setup_model_collision(self, model, collision_shape):
        scale = model.getScale()
        col_node = CollisionNode('model')
        col_node.addSolid(collision_shape)
        col_nodepath = model.attachNewNode(col_node)

        # Робимо колізії видимими для налагодження
        # col_nodepath.show()

        # Додаємо об'єкт колізії до обробника
        self.cTrav.addCollider(col_nodepath, self.pusher)
        self.pusher.addCollider(col_nodepath, model)
    def add_collision_mesh(self, model):
        # Шукаємо всі GeomNode у моделі
        geom_nodes = model.findAllMatches('**/+GeomNode')

        for node_path in geom_nodes:
            geom_node = node_path.node()
            for i in range(geom_node.getNumGeoms()):
                geom = geom_node.getGeom(i)
                vdata = geom.getVertexData()
                vertex_reader = GeomVertexReader(vdata, 'vertex')

                # Створюємо CollisionNode
                collision_node = CollisionNode('collision_mesh')
                collision_node_path = model.attachNewNode(collision_node)

                # Читаємо трикутники з геометрії
                for prim in geom.primitives:
                    prim = prim.decompose()  # Розділити примітиви на трикутники
                    for p in range(prim.getNumPrimitives()):
                        start = prim.getPrimitiveStart(p)
                        end = prim.getPrimitiveEnd(p)
                        vertices = []

                        for i in range(start, end):
                            index = prim.getVertex(i)
                            vertex_reader.setRow(index)
                            vertex = vertex_reader.getData3()
                            vertices.append(vertex)

                        # Додаємо трикутник до CollisionPolygon
                        if len(vertices) == 3:  # Тільки трикутники
                            collision_node.addSolid(CollisionPolygon(*vertices))

                # Налаштування маски колізій
                collision_node_path.setCollideMask(BitMask32.bit(1))

                # Для налагодження: показати колізії
                # collision_node_path.show()

    def check_collision(self, obj1, obj2, threshold=5.0):
        distance = (obj1.getPos() - obj2.getPos()).length()
        return distance < threshold

app = Game()
app.run()