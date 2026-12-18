# Actividad 14 — Trazado virtual

Programa principal: `trazado_ros_figuras_home.py`. Se conservaron las versiones anteriores y los seis registros originales. Los módulos compartidos se ubican en las actividades 9 y 12.

Desde la carpeta raíz del laboratorio, después de cargar ROS 2 y confirmar el controlador virtual (sin hardware real):

```bash
PYTHONPATH="$PWD/Actividad_09:$PWD/Actividad_12${PYTHONPATH:+:$PYTHONPATH}" \
  python3 Actividad_14/trazado_ros_figuras_home.py
```

En RViz, añadir MarkerArray con el tópico `/actividad14/trazado`. Se necesitan los marcos `phantomx_pincher_arm_base_link` y `phantomx_pincher_end_effector` y el controlador con `/pincher/joint_states_raw`.
