#!/usr/bin/env python3
import rclpy
import math
import random
from rclpy.node import Node
from functools import partial
from turtlesim_interfaces.msg import Turtle, TurtleArray
from turtlesim.srv import Spawn, Kill
from turtlesim_interfaces.srv import CatchTurtle

class SpawnTurtle(Node):
    def __init__(self):
        super().__init__("spawn_turtle")
        self.new_turtle_publisher_ = self.create_publisher(TurtleArray, "new_turtles", 10)
        self.call_catch_turtle_service_ = self.create_service(
            CatchTurtle, "/catch_turtle", self.catch_turtle_callback
        )
        self.timer = self.create_timer(8.0, self.spawn_turtle)
        self.new_turtles_ = []

    def publish_new_turtles(self):
        msg = TurtleArray()
        msg.turtles = self.new_turtles_
        self.new_turtle_publisher_.publish(msg)

    def catch_turtle_callback(self, request, response):
        self.call_kill_server(request.name)
        response.success = True
        return response

    def call_kill_server(self, turtle_name):
        client_ = self.create_client(Kill, "/kill")
        while not client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("Waiting for service '/kill'...")

        request = Kill.Request()
        request.name = turtle_name

        future = client_.call_async(request)
        future.add_done_callback(partial(self.callback_call_kill, turtle_name=turtle_name))

    def callback_call_kill(self, future, turtle_name):
        try:
            future.result()
            for i, turtle in enumerate(self.new_turtles_):
                if turtle.name == turtle_name:
                    del self.new_turtles_[i]
                    self.publish_new_turtles()
                    break
        except Exception as e:
            self.get_logger().error(f"Service call failed: {e!r}")

    def spawn_turtle(self):
        x = random.uniform(0, 10)
        y = random.uniform(0, 10)
        theta = random.uniform(0, 2 * math.pi)
        self.call_spawn_turtle(x, y, theta, f"turtle_{random.randint(1, 100)}")


    def call_spawn_turtle(self, x, y, theta, turtle_name):
        client_ = self.create_client(Spawn, "/spawn")
        while not client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("Waiting for service 'SpawnTurtle' to become available...")

        request = Spawn.Request()
        request.x = x
        request.y = y
        request.theta = theta
        request.name = turtle_name

        future = client_.call_async(request)
        future.add_done_callback(partial(self.callback_call_spawn_turtle, x=x, y=y, theta=theta, turtle_name=turtle_name))


    def call_kill_turtle(self, turtle_name):
        client_ = self.create_client(Kill, "/kill")
        while not client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("Waiting for service 'KillTurtle' to become available...")

        request = Kill.Request()
        request.name = turtle_name

        future = client_.call_async(request)
        future.add_done_callback(partial(self.callback_call_kill_turtle, turtle_name=turtle_name))





    def callback_call_kill_turtle(self, future, turtle_name):
        try:
            future.result()
            for i, turtle in enumerate(self.new_turtles_):
                if turtle.name == turtle_name:
                    del self.new_turtles_[i]
                    self.publish_new_turtles()
                    break
        except Exception as e:
            self.get_logger().error(f"Service call failed: {e!r}")

    def callback_call_spawn_turtle(self, future, x, y, theta, turtle_name):
        try:
            response = future.result()
            if response.name != "":
                self.get_logger().info(f"Turtle spawned at ({x}, {y}) with orientation {theta} and name '{turtle_name}'")
                new_turtle = Turtle()
                new_turtle.name = turtle_name
                new_turtle.x = x
                new_turtle.y = y
                new_turtle.theta = theta
                self.new_turtles_.append(new_turtle)
                self.publish_new_turtles()
            else:
                self.get_logger().error(f"Failed to spawn turtle with name '{turtle_name}'")

        except Exception as e:
            self.get_logger().error(f"Service call failed: {e!r}")

def main(args=None):
    rclpy.init(args=args)
    node = SpawnTurtle()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main() 