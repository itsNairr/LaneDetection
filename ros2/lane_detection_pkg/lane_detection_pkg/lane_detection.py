import os
import cv2
import numpy as np
from ultralytics import YOLO

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy, QoSLivelinessPolicy
import message_filters
from cv_bridge import CvBridge
from sensor_msgs.msg import Image
from std_msgs.msg import String
from geometry_msgs.msg import Point, Vector3, Quaternion
from vision_msgs.msg import BoundingBox3D 
from ament_index_python.packages import get_package_share_directory

from autodrive_msgs.msg import Detection, Stopline


class LaneDetection(Node):

    def __init__(self):
        super().__init__('lane_detection')

        self.bridge = CvBridge()

        params_dir = ''
        break_next = False
        for dir in get_package_share_directory('lane_detection_pkg').split('/'):
            if dir == 'install':
                params_dir += 'src/'
                break_next = True
            else:
                params_dir += dir
                if break_next:
                    break
                params_dir += '/'
        params_path = os.path.join(params_dir, 'lane_detection_pkg', 'models', 'laneDetection.pt')
        self.model = YOLO(params_path)
        
        qos_profile = QoSProfile(
            history=rclpy.qos.HistoryPolicy.KEEP_LAST,  # Required history policy
            depth=1,  # Required if using KEEP_LAST
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            durability=QoSDurabilityPolicy.VOLATILE,
            liveliness=QoSLivelinessPolicy.AUTOMATIC
        )


        """ SUBSCRIBERS """
        """ Use below if cameras are synced """
        '''
        self.left_camera_subscription = self.create_subscription(
            Image,
            '/cameras/left',
            self.left_camera_callback,
            qos_profile=qos_profile)
        self.left_camera_subscription

    
        self.right_camera_subscription = self.create_subscription(
            Image,
            '/cameras/right',
            self.right_camera_callback,
            qos_profile=qos_profile)
        self.right_camera_subscription
        '''
        self.center_camera_subscription = self.create_subscription(
            Image,
            '/cameras/center',
            self.center_camera_callback,
            qos_profile=qos_profile)
        self.center_camera_subscription
        

        """ PUBLISHERS """
        self.stopline_publisher_ = self.create_publisher(Detection, 'stopline', 10)
        self.mask_publisher_center = self.create_publisher(Image, "lane_detection_mask_center", 10)
        self.mask_publisher_right = self.create_publisher(Image, "lane_detection_mask_right", 10)
        self.mask_publisher_left = self.create_publisher(Image, "lane_detection_mask_left", 10)


        self.NUM_CLASSES = 8
        self.grayscale_values = np.arange(self.NUM_CLASSES, dtype=np.uint8)  # Values 0-7 for classes


        """ Use below if cameras aren't synced"""
        # Create subscribers for the three cameras
    #     center_sub = message_filters.Subscriber(self, Image, '/cameras/center', qos_profile=qos_profile)
    #     left_sub = message_filters.Subscriber(self, Image, '/cameras/left', qos_profile=qos_profile)
    #     right_sub = message_filters.Subscriber(self, Image, '/cameras/right', qos_profile=qos_profile)

    #     camera_sync = message_filters.ApproximateTimeSynchronizer(
    #         [center_sub, left_sub, right_sub], queue_size=10, slop=0.1
    #     )
    #     camera_sync.registerCallback(self.camera_sync_callback)

    # def camera_sync_callback(self, center_msg, left_msg, right_msg):
    #     """Callback function for synchronized images"""
    #     self.get_logger().info(f"Received synchronized images:\n"
    #                            f"Center timestamp: {center_msg.header.stamp.sec}.{center_msg.header.stamp.nanosec}\n"
    #                            f"Left timestamp: {left_msg.header.stamp.sec}.{left_msg.header.stamp.nanosec}\n"
    #                            f"Right timestamp: {right_msg.header.stamp.sec}.{right_msg.header.stamp.nanosec}")


    def left_camera_callback(self, msg):
        self.left_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

        detections, output_mask = self.process_camera_image(self.left_image)

        # Publish Stopline Detections
        self.stopline_publisher_.publish(detections)

        # Publish Grayscale Mask as Image
        mask_img = self.bridge.cv2_to_imgmsg(output_mask, encoding="mono8")

        detections.header = msg.header
        mask_img.header = msg.header

        self.mask_publisher_left.publish(mask_img)

    def right_camera_callback(self, msg):
        self.right_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

        detections, output_mask = self.process_camera_image(self.right_image)

        # Publish Stopline Detections
        self.stopline_publisher_.publish(detections)

        # Publish Grayscale Mask as Image
        mask_img = self.bridge.cv2_to_imgmsg(output_mask, encoding="mono8")

        detections.header = msg.header
        mask_img.header = msg.header

        self.mask_publisher_right.publish(mask_img)

        
    def center_camera_callback(self, msg):
        self.center_image = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

        detections, output_mask = self.process_camera_image(self.center_image)

        # Publish Stopline Detections
        self.stopline_publisher_.publish(detections)

        # Publish Grayscale Mask as Image
        mask_img = self.bridge.cv2_to_imgmsg(output_mask, encoding="mono8")

        detections.header = msg.header
        mask_img.header = msg.header

        self.mask_publisher_center.publish(mask_img)


    def process_camera_image(self, image):
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

        # Run YOLOv8 inference
        results = self.model(rgb_image, imgsz=1280, show_labels=False, show_boxes=False)
        result = results[0]

        boxes = result.boxes
        masks = result.masks

        # Initialize output data
        output_mask = np.full((image.shape[0], image.shape[1]), 255, dtype=np.uint8)  # White background
        detections = Detection()
        id_counter = 0

        if masks is not None and boxes is not None:
            class_indices = boxes.cls.cpu().numpy().astype(int)
            class_names = result.names
            mask_data = masks.data.cpu().numpy()

            for i, (mask, class_index) in enumerate(zip(mask_data, class_indices)):
                class_name = class_names[class_index]

                # Process Stopline Detections
                if class_name == "Limit Line":
                    id_counter += 1
                    stopline = Stopline()
                    stopline.detection.bounding_box.center.position.x = 0.0
                    stopline.detection.bounding_box.center.position.y = float(boxes.xyxy[i][0].cpu().numpy())
                    stopline.detection.bounding_box.center.position.z = float(boxes.xyxy[i][3].cpu().numpy())
                    stopline.detection.bounding_box.center.orientation.x = 0.0
                    stopline.detection.bounding_box.center.orientation.y = 0.0
                    stopline.detection.bounding_box.center.orientation.z = 0.0
                    stopline.detection.bounding_box.center.orientation.w = 0.0
                    stopline.detection.bounding_box.size.x = 0.0
                    stopline.detection.bounding_box.size.y = float(boxes.xywh[i][2].cpu().numpy())
                    stopline.detection.bounding_box.size.z = float(boxes.xywh[i][3].cpu().numpy())
                    stopline.detection.velocity.x = 0.0
                    stopline.detection.velocity.y = 0.0
                    stopline.detection.velocity.z = 0.0
                    stopline.detection.id = id_counter
                    stopline.stopline_confidence = float(boxes.conf[i].cpu().numpy())
                    detections.stop_lines.append(stopline)

                # Process Mask Output
                gray_value = self.grayscale_values[class_index % self.NUM_CLASSES]  # Assign grayscale value
                mask_resized = cv2.resize(mask, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)
                output_mask[mask_resized > 0.5] = gray_value  # Apply class mask

        return detections, output_mask

        # Debugging (optional)
        # cv2.imshow("Grayscale Mask", output_mask)
        # cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)

    lane_detection = LaneDetection()

    rclpy.spin(lane_detection)

    lane_detection.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
