## OPEN THRREE TERMINALLS 
Execute this command in all the three
``` 
source /opt/ros/humble/setup.bash
```

```
cd ~/turtlesense
```

## In Terminal 1
```
ros2 run turtlesim turtlesim_node
```
## In Terminal 2
For Task A:
```
python3 pose_subscriber.py
```

For Task B:
```
python3 wall_avoider.py
```

For Task C:
```
python3 p_controller.py
```
## ADDiTIONAL FOR TASK B and C

#### For Task B:

### In Terminal 2 Run
```
python3 wall_avoider1.py
```
### In Terminal 3 Run 
```
ros2 run turtlesim turtle_teleop_key --ros-args -r /turtle1/cmd_vel:=/teleop_cmd_vel
```

#### For Task C:

### In Terminal 2 Run
```
python3 p_controller1.py
```
### In Terminal 3 Run 
```
ros2 run turtlesim turtle_teleop_key --ros-args -r /turtle1/cmd_vel:=/teleop_cmd_vel
```
