# ROS 2 A* Útvonaltervező és Vizualizációs Csomag (`rok_q0o_nagybeadando`)

[![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-blue)](https://docs.ros.org/en/humble/)
[![Python 3.10](https://img.shields.io/badge/Python-3.10-green)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Ez a projekt egy 2D-s rácstérképen működő **A\* (A-Star) útvonaltervező** implementációja és **RViz2** vizualizációja ROS 2 Humble környezetben, Python nyelven.

---

## Főbb funkciók

* **2D A\* Útvonaltervező (`a_star_solver.py`):** Prioritási soros (`heapq`) keresőalgoritmus Euklideszi és Manhattan heurisztikával, opcionális átlós mozgással.
* **ROS 2 Integráció (`planner_node.py`):** Publikálja az akadálytérképet (`nav_msgs/OccupancyGrid`), a tervezett útvonalat (`nav_msgs/Path`), valamint a keresés során bejárt cellákat és a kezdő-/célpontokat (`visualization_msgs/MarkerArray`).
* **Interaktív Célpont-választás:** Az RViz2 **2D Goal Pose** eszközével a felhasználó valós időben jelölhet ki új célpontot a térképen, mire a rendszer azonnal újraszámolja az ütközésmentes utat.

---

## Rendszerarchitektúra és ROS 2 Topikok

| Topik név | Üzenettípus | Irány | Leírás |
| :--- | :--- | :--- | :--- |
| `/map` | `nav_msgs/msg/OccupancyGrid` | Publisher | A 20×20-as bináris akadálytérkép (`Transient Local` QoS). |
| `/calculated_path` | `nav_msgs/msg/Path` | Publisher | A kiszámított optimális, ütközésmentes útvonal koordinátái. |
| `/visualization_marker_array` | `visualization_msgs/msg/MarkerArray` | Publisher | A bejárt csomópontok (kék), a start (zöld) és a cél (piros) jelölése. |
| `/goal_pose` | `geometry_msgs/msg/PoseStamped` | Subscriber | Az RViz2 `2D Goal Pose` eszközéből érkező új célkoordináták. |

---

## Telepítés és Futtatás

1. **Klónozd a repót a ROS 2 munkaterületed `src` mappájába:**
   ```bash
   cd ~/ros2_ws/src
   git clone [https://github.com/norbiroka-sys/rok_q0o_nagybeadando.git](https://github.com/norbiroka-sys/rok_q0o_nagybeadando.git)
   ```

2. **Fordítsd le a csomagot `colcon` segítségével:**
   ```bash
   cd ~/ros2_ws
   colcon build --packages-select rok_q0o_nagybeadando
   source install/setup.bash
   ```

3. **Indítsd el a tervezőt és az RViz2 vizualizációt:**
   ```bash
   ros2 launch rok_q0o_nagybeadando planner.launch.py
   ```

4. **Interaktív használat RViz2-ben:**
   * Kattints a felső eszköztáron a **2D Goal Pose** ikonra.
   * Kattints bárhová a fehér térképen egy szabad mezőre — a piros céljelölő áthelyeződik, az algoritmus pedig azonnal kirajzolja az új legrövidebb utat.

---

## Vizualizáció (RViz2)

![RViz2 Demo](docs/rviz_demo.png)

*(A fehér mezők a szabad területet, a fekete cellák az akadályokat, a világoskék kockák az A\* által megvizsgált csomópontokat, a zöld és piros gömbök a kezdő- és célpontot, a zöld vonal pedig a tervezett útvonalat jelölik.)*

---

## Készítő

* **Hallgató:** Norbi (`norbiroka-sys`)
* **Csomagnév:** `rok_q0o_nagybeadando`
