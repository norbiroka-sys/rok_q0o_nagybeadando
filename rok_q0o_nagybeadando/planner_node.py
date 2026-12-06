import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy
from nav_msgs.msg import OccupancyGrid, Path
from geometry_msgs.msg import PoseStamped, Point
from visualization_msgs.msg import Marker, MarkerArray
from std_msgs.msg import Header
from rok_q0o_nagybeadando.a_star_solver import AStarSolver


class AStarPlannerNode(Node):
    def __init__(self):
        super().__init__('a_star_planner_node')

        self.declare_parameter('grid_width', 20)
        self.declare_parameter('grid_height', 20)
        self.declare_parameter('resolution', 0.5)

        self.width = self.get_parameter('grid_width').value
        self.height = self.get_parameter('grid_height').value
        self.resolution = self.get_parameter('resolution').value

        self.solver = AStarSolver(allow_diagonal=True)

        map_qos = QoSProfile(
            depth=1,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE
        )

        self.grid_pub = self.create_publisher(OccupancyGrid, '/map', map_qos)
        self.path_pub = self.create_publisher(Path, '/calculated_path', 10)
        self.marker_pub = self.create_publisher(MarkerArray, '/visualization_marker_array', 10)

        self.goal_sub_1 = self.create_subscription(PoseStamped, '/goal_pose', self.goal_callback, 10)
        self.goal_sub_2 = self.create_subscription(PoseStamped, '/move_base_simple/goal', self.goal_callback, 10)

        self.grid_data = [[0 for _ in range(self.width)] for _ in range(self.height)]
        self.add_sample_obstacles()

        self.start_pos = (2, 2)
        self.goal_pos = (17, 17)

        self.timer = self.create_timer(1.0, self.plan_and_publish)
        self.get_logger().info(f'A* Planner Node elindult! Start: {self.start_pos}, Goal: {self.goal_pos}')

    def add_sample_obstacles(self):
        for y in range(5, 15):
            self.grid_data[y][8] = 1
        for x in range(3, 12):
            self.grid_data[12][x] = 1

    def goal_callback(self, msg: PoseStamped):
        gx = int(msg.pose.position.x / self.resolution)
        gy = int(msg.pose.position.y / self.resolution)
        self.get_logger().info(f'Kattintas erkezett: ({msg.pose.position.x:.2f}, {msg.pose.position.y:.2f}) -> cella: ({gx}, {gy})')

        if 0 <= gx < self.width and 0 <= gy < self.height:
            if self.grid_data[gy][gx] == 1:
                self.get_logger().warn(f'Akadalyra kattintottal ({gx}, {gy})! Valassz szabad mezot.')
                return
            self.goal_pos = (gx, gy)
            self.get_logger().info(f'Uj celpont beallitva: {self.goal_pos}')
            self.plan_and_publish()
        else:
            self.get_logger().warn(f'A kijelolt pont ({gx}, {gy}) a terkepen kivul esik.')

    def create_point_marker(self, header, marker_id, cell, r, g, b):
        marker = Marker()
        marker.header = header
        marker.ns = "visited"
        marker.id = marker_id
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = (cell[0] + 0.5) * self.resolution
        marker.pose.position.y = (cell[1] + 0.5) * self.resolution
        marker.pose.position.z = 0.15
        marker.scale.x = self.resolution * 1.1
        marker.scale.y = self.resolution * 1.1
        marker.scale.z = 0.25
        marker.color.r = r
        marker.color.g = g
        marker.color.b = b
        marker.color.a = 1.0
        return marker

    def plan_and_publish(self):
        now = self.get_clock().now().to_msg()
        header = Header(stamp=now, frame_id='map')

        grid_msg = OccupancyGrid()
        grid_msg.header = header
        grid_msg.info.resolution = self.resolution
        grid_msg.info.width = self.width
        grid_msg.info.height = self.height

        flat_grid = []
        for row in self.grid_data:
            for cell in row:
                flat_grid.append(100 if cell == 1 else 0)
        grid_msg.data = flat_grid
        self.grid_pub.publish(grid_msg)

        path_cells, visited_cells = self.solver.solve(self.grid_data, self.start_pos, self.goal_pos)

        path_msg = Path()
        path_msg.header = header
        for cx, cy in path_cells:
            pose = PoseStamped()
            pose.header = header
            pose.pose.position.x = (cx + 0.5) * self.resolution
            pose.pose.position.y = (cy + 0.5) * self.resolution
            path_msg.poses.append(pose)
        self.path_pub.publish(path_msg)

        marker_array = MarkerArray()

        visited_marker = Marker()
        visited_marker.header = header
        visited_marker.ns = "visited"
        visited_marker.id = 0
        visited_marker.type = Marker.CUBE_LIST
        visited_marker.action = Marker.ADD
        visited_marker.scale.x = self.resolution * 0.8
        visited_marker.scale.y = self.resolution * 0.8
        visited_marker.scale.z = 0.02
        visited_marker.color.r = 0.2
        visited_marker.color.g = 0.4
        visited_marker.color.b = 1.0
        visited_marker.color.a = 0.45

        for vx, vy in visited_cells:
            p = Point()
            p.x = (vx + 0.5) * self.resolution
            p.y = (vy + 0.5) * self.resolution
            p.z = 0.01
            visited_marker.points.append(p)

        marker_array.markers.append(visited_marker)
        marker_array.markers.append(
            self.create_point_marker(header, 1, self.start_pos, 0.1, 0.9, 0.2)
        )
        marker_array.markers.append(
            self.create_point_marker(header, 2, self.goal_pos, 0.95, 0.1, 0.1)
        )

        self.marker_pub.publish(marker_array)


def main(args=None):
    rclpy.init(args=args)
    node = AStarPlannerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
