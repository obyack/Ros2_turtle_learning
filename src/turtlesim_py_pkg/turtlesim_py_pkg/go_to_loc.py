#!/usr/bin/env python3
from functools import partial
import sys
import math
from urllib import response
import rclpy
from rclpy.node import Node
from turtlesim.msg import Pose
from geometry_msgs.msg import Twist 
from turtlesim_interfaces.msg import Turtle
from turtlesim_interfaces.msg import TurtleArray
from functools import partial
from turtlesim_interfaces.srv import CatchTurtle


class GoToLocation(Node):
    def __init__(self):
        super().__init__("go_to_loc_node")
        self.coeff = 1.5
        self.pose_threshold = 0.3
        self.pose_threshold_angle = 0.03

        self.pose_ = None
        self.new_turtle_to_catch_ = None
       
       
        self.publisher_ = self.create_publisher(Twist, "/turtle1/cmd_vel", 10)
        self.subscriber_ = self.create_subscription(Pose, "/turtle1/pose", self.pose_callback, 10)
        self.new_turtle_subscriber_ = self.create_subscription(TurtleArray, "/new_turtles", self.new_turtle_callback, 10)
     
        self.timer = self.create_timer(0.05, self.turtle_controller)
               

        self.get_logger().info("Go To Location has been started!")

    def pose_callback(self, msg):
        self.pose_ = msg

    def new_turtle_callback(self, msg):
        if len(msg.turtles) > 0:
            self.new_turtle_to_catch_ = msg.turtles[0]

    def turtle_controller(self):
        if self.pose_ == None or self.new_turtle_to_catch_ == None:
            return
        msg = Twist()
        dist_x = self.new_turtle_to_catch_.x - self.pose_.x
        dist_y = self.new_turtle_to_catch_.y - self.pose_.y

        distance = math.sqrt(dist_x**2 + dist_y**2)
        target_angle = math.atan2(dist_y, dist_x)

        angle_diff = target_angle - self.pose_.theta
        if angle_diff > math.pi:
            angle_diff -= 2 * math.pi
        elif angle_diff < -math.pi:
            angle_diff += 2 * math.pi

        if abs(angle_diff) > self.pose_threshold_angle:
            msg.angular.z = angle_diff * self.coeff
        else:
            if distance >= self.pose_threshold:
                msg.linear.x = distance * self.coeff
            else:
                msg.linear.x = 0.0
                msg.angular.z = 0.0
                self.call_catch_turtle_server(self.new_turtle_to_catch_.name)
                self.new_turtle_to_catch_ = None
                self.get_logger().info("Turtle has reached the target location!")

        self.publisher_.publish(msg)


    def call_catch_turtle_server(self, turtle_name):
        client_ = self.create_client(CatchTurtle, "/catch_turtle")
        while not client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().warn("Waiting for service 'CatchTurtle' to become available...")

        request = CatchTurtle.Request()
        request.name = turtle_name

        future = client_.call_async(request)
        future.add_done_callback(partial(self.callback_call_catch_turtle, turtle_name=turtle_name))





    def callback_call_catch_turtle(self, future, turtle_name):
        try:
            response = future.result()
            self.get_logger().info(f"Service call to catch turtle '{turtle_name}' was successful: {response.success}")
          
        except Exception as e:
            self.get_logger().error(f"Service call failed: {e!r}")


    
def main(args=None):
    rclpy.init(args=args)
    node = GoToLocation()
    rclpy.spin(node)
    rclpy.shutdown()


if __name__ == "__main__":
    main() 