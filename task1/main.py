from collections import deque
from graph import BASE_EDGES, draw_graph

# Список усіх вершин мережі:
# 0 - спільне Джерело, 21 - спільний Стік, а 1..20 - 20 реальних об'єктів мережі
NODES = [
    "Джерело",      # 0
    "Термінал 1",   # 1
    "Термінал 2",   # 2
    "Склад 1",      # 3
    "Склад 2",      # 4
    "Склад 3",      # 5
    "Склад 4",      # 6
    "Магазин 1",    # 7
    "Магазин 2",    # 8
    "Магазин 3",    # 9
    "Магазин 4",    # 10
    "Магазин 5",    # 11
    "Магазин 6",    # 12
    "Магазин 7",    # 13
    "Магазин 8",    # 14
    "Магазин 9",    # 15
    "Магазин 10",   # 16
    "Магазин 11",   # 17
    "Магазин 12",   # 18
    "Магазин 13",   # 19
    "Магазин 14",   # 20
    "Стік",         # 21
]

NODE_INDEX = {name: i for i, name in enumerate(NODES)}


def build_capacity_matrix(edges):
    """Створює матрицю пропускної здатності для заданого списку ребер."""
    n = len(NODES)
    capacity = [[0] * n for _ in range(n)]

    for u_name, v_name, cap in edges:
        u = NODE_INDEX[u_name]
        v = NODE_INDEX[v_name]
        capacity[u][v] = cap

    # Підключаємо спільне Джерело до терміналів (сума їхніх вихідних каналів)
    for terminal in ["Термінал 1", "Термінал 2"]:
        t_idx = NODE_INDEX[terminal]
        capacity[0][t_idx] = sum(capacity[t_idx])

    # Підключаємо всі магазини до спільного Стоку (сума їхніх вхідних каналів)
    sink_idx = NODE_INDEX["Стік"]
    for i in range(1, 15):
        shop_idx = NODE_INDEX[f"Магазин {i}"]
        incoming_cap = sum(capacity[row][shop_idx] for row in range(n))
        capacity[shop_idx][sink_idx] = incoming_cap

    return capacity


def bfs(capacity_matrix, flow_matrix, source, sink, parent):
    """Пошук збільшуючого шляху в ширину (BFS)."""
    visited = [False] * len(capacity_matrix)
    queue = deque([source])
    visited[source] = True

    while queue:
        current = queue.popleft()
        for neighbor in range(len(capacity_matrix)):
            residual = capacity_matrix[current][neighbor] - flow_matrix[current][neighbor]
            if not visited[neighbor] and residual > 0:
                parent[neighbor] = current
                visited[neighbor] = True
                if neighbor == sink:
                    return True
                queue.append(neighbor)

    return False


def edmonds_karp(capacity_matrix, source, sink):
    """Алгоритм Едмондса-Карпа: повертає макс. потік, матрицю потоків та історію кроків."""
    num_nodes = len(capacity_matrix)
    flow_matrix = [[0] * num_nodes for _ in range(num_nodes)]
    parent = [-1] * num_nodes
    max_flow = 0
    steps = []

    while bfs(capacity_matrix, flow_matrix, source, sink, parent):
        # 1. Шукаємо мінімальну залишкову пропускну здатність на шляху
        path_flow = float("inf")
        current = sink
        path_nodes = []

        while current != source:
            path_nodes.append(NODES[current])
            prev = parent[current]
            residual = capacity_matrix[prev][current] - flow_matrix[prev][current]
            path_flow = min(path_flow, residual)
            current = prev
        path_nodes.append(NODES[source])
        path_nodes.reverse()

        # 2. Оновлюємо потоки вздовж знайденого шляху
        current = sink
        while current != source:
            prev = parent[current]
            flow_matrix[prev][current] += path_flow
            flow_matrix[current][prev] -= path_flow
            current = prev

        max_flow += path_flow
        real_route = " -> ".join(path_nodes[1:-1])
        steps.append((real_route, path_flow))

    return max_flow, flow_matrix, steps


def get_terminal_to_shop_flows(capacity_matrix, flow_matrix):
    """Обчислює фактичний потік від кожного термінала до кожного доступного магазину."""
    terminals = ["Термінал 1", "Термінал 2"]
    warehouses = ["Склад 1", "Склад 2", "Склад 3", "Склад 4"]
    shops = [f"Магазин {i}" for i in range(1, 15)]

    result = {}
    for t_name in terminals:
        t_idx = NODE_INDEX[t_name]
        for w_name in warehouses:
            w_idx = NODE_INDEX[w_name]
            if capacity_matrix[t_idx][w_idx] > 0:
                for s_name in shops:
                    s_idx = NODE_INDEX[s_name]
                    if capacity_matrix[w_idx][s_idx] > 0:
                        result[(t_name, s_name)] = 0

    for w_name in warehouses:
        w_idx = NODE_INDEX[w_name]
        in_flows = [
            [t_name, flow_matrix[NODE_INDEX[t_name]][w_idx]]
            for t_name in terminals
            if flow_matrix[NODE_INDEX[t_name]][w_idx] > 0
        ]
        out_flows = [
            [s_name, flow_matrix[w_idx][NODE_INDEX[s_name]]]
            for s_name in shops
            if flow_matrix[w_idx][NODE_INDEX[s_name]] > 0
        ]

        i, j = 0, 0
        while i < len(in_flows) and j < len(out_flows):
            amount = min(in_flows[i][1], out_flows[j][1])
            result[(in_flows[i][0], out_flows[j][0])] += amount
            in_flows[i][1] -= amount
            out_flows[j][1] -= amount
            if in_flows[i][1] == 0:
                i += 1
            if out_flows[j][1] == 0:
                j += 1

    return result


def run_simulation(title, edges):
    print("=" * 65)
    print(title)
    print("=" * 65)

    capacity = build_capacity_matrix(edges)
    source = NODE_INDEX["Джерело"]
    sink = NODE_INDEX["Стік"]

    max_flow, flow_matrix, steps = edmonds_karp(capacity, source, sink)

    print("\nПокроковий пошук збільшуючих шляхів:")
    for idx, (route, flow) in enumerate(steps, start=1):
        print(f"  Крок {idx:2d}: {route:<38} | +{flow} од.")

    t1_flow = flow_matrix[source][NODE_INDEX["Термінал 1"]]
    t2_flow = flow_matrix[source][NODE_INDEX["Термінал 2"]]

    print(f"\nЗагальний максимальний потік: {max_flow} одиниць")
    print(f"  - Потік від Термінала 1: {t1_flow} одиниць")
    print(f"  - Потік від Термінала 2: {t2_flow} одиниць")

    table = get_terminal_to_shop_flows(capacity, flow_matrix)
    print("\nТаблиця потоків (Термінал -> Магазин):")
    print(f"{'Термінал':<14} | {'Магазин':<14} | {'Фактичний Потік (одиниць)'}")
    print("-" * 58)
    for (t_name, s_name), val in table.items():
        print(f"{t_name:<14} | {s_name:<14} | {val}")
    print()


if __name__ == "__main__":
    # 1. Базова задача
    run_simulation("БАЗОВА ЗАДАЧА: Логістична мережа", BASE_EDGES)
    draw_graph(BASE_EDGES, "Логістична мережа (базова задача)")

    # 2. Додаткова задача (Варіант №3): додаємо Термінал 1 -> Склад 4 (ємність 20)
    variant3_edges = BASE_EDGES + [("Термінал 1", "Склад 4", 20)]
    run_simulation(
        "ВАРІАНТ №3: Додано зв'язок 'Термінал 1 -> Склад 4' (ємність 20)",
        variant3_edges,
    )
    draw_graph(
        variant3_edges,
        "Логістична мережа (Варіант №3: додано Термінал 1 -> Склад 4)",
    )
