# =====================================1 итерация=====================================
# import pandas as pd
# import matplotlib.pyplot as plt
# import numpy as np
#
# # ===================== ДАННЫЕ =====================
# # Абсолютные значения
# abs_data = {
#     'Модель': ['qwen3-vl-30b-a3b-thinking', 'T-pro-it-2.0', 'deepseek-chat-v3-0324'],
#     'красный': [30, 19, 13],
#     'желтый': [13, 15, 28],
#     'зеленый': [17, 26, 19]
# }
# df_abs = pd.DataFrame(abs_data).set_index('Модель')
#
# # Процентные данные (числа, знак % будет добавлен на график)
# perc_data = {
#     'Модель': ['qwen3-vl-30b-a3b-thinking', 'T-pro-it-2.0', 'deepseek-chat-v3-0324'],
#     'красный': [50, 32, 22],
#     'желтый': [22, 25, 47],
#     'зеленый': [28, 43, 32]   # сумма по deepseek = 101% (оставлено как в исходной таблице)
# }
# df_perc = pd.DataFrame(perc_data).set_index('Модель')
#
# # Цветовая схема
# colors = {'красный': '#e63946', 'желтый': '#f4a261', 'зеленый': '#2a9d8f'}
#
# # Стиль оформления
# plt.style.use('seaborn-v0_8-darkgrid')
#
# # ===================== ГРАФИК 1: Абсолютные значения (группированные столбцы) + Проценты (stacked) =====================
# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
#
# # ---- Группированная диаграмма для абсолютных значений ----
# x = np.arange(len(df_abs.index))
# width = 0.25
# multiplier = 0
#
# for color_name, color_hex in colors.items():
#     offset = width * multiplier
#     bars = ax1.bar(x + offset, df_abs[color_name], width, label=color_name, color=color_hex)
#     # Подписи значений над столбцами
#     for bar in bars:
#         height = bar.get_height()
#         ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
#                  f'{int(height)}', ha='center', va='bottom', fontsize=9)
#     multiplier += 1
#
# ax1.set_xlabel('Модель', fontsize=12)
# ax1.set_ylabel('Абсолютные значения', fontsize=12)
# ax1.set_title('Сравнение абсолютных значений по цветам', fontsize=14)
# ax1.set_xticks(x + width, df_abs.index, rotation=15, ha='right')
# ax1.legend(title='Цвет', loc='upper left')
# ax1.grid(axis='y', linestyle='--', alpha=0.7)
#
# # ---- Диаграмма с накоплением для процентных данных ----
# bottom = np.zeros(len(df_perc.index))
# for color_name, color_hex in colors.items():
#     bars = ax2.bar(df_perc.index, df_perc[color_name], bottom=bottom, label=color_name, color=color_hex)
#     # Подписи процентов внутри столбцов
#     for bar, val in zip(bars, df_perc[color_name]):
#         if val > 5:  # показываем только значимые значения
#             ax2.text(bar.get_x() + bar.get_width()/2., bar.get_y() + val/2,
#                      f'{val}%', ha='center', va='center', fontsize=9, color='white', fontweight='bold')
#     bottom += df_perc[color_name]
#
# ax2.set_xlabel('Модель', fontsize=12)
# ax2.set_ylabel('Проценты (%)', fontsize=12)
# ax2.set_title('Процентное распределение цветов по моделям (100% stacked)', fontsize=14)
# ax2.set_xticklabels(df_perc.index, rotation=15, ha='right')
# ax2.legend(title='Цвет', loc='upper left')
# ax2.grid(axis='y', linestyle='--', alpha=0.7)
#
# plt.tight_layout()
# plt.show()
#
# # ===================== ГРАФИК 2: Круговые диаграммы для каждой модели (проценты) =====================
# fig2, axes = plt.subplots(1, 3, figsize=(15, 5))
# for i, model in enumerate(df_perc.index):
#     ax = axes[i]
#     values = df_perc.loc[model].values
#     labels = df_perc.columns
#     colors_pie = [colors[label] for label in labels]
#     wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%',
#                                       colors=colors_pie, startangle=90,
#                                       textprops={'fontsize': 10})
#     ax.set_title(model, fontsize=12)
#     for autotext in autotexts:
#         autotext.set_color('white')
#         autotext.set_fontweight('bold')
# fig2.suptitle('Распределение цветов по моделям', fontsize=16)
# plt.tight_layout()
# plt.show()

# =====================================2 итерация=====================================
# import pandas as pd
# import matplotlib.pyplot as plt
# import numpy as np
#
# # ===================== ДАННЫЕ =====================
# # Абсолютные значения
# abs_data = {
#     'Модель': ['qwen3', 'T-pro-it-2.0', 'deepseek'],
#     'красный': [26, 19, 21],
#     'желтый': [18, 23, 15],
#     'зеленый': [16, 18, 24]
# }
# df_abs = pd.DataFrame(abs_data).set_index('Модель')
#
# # Процентные данные
# perc_data = {
#     'Модель': ['qwen3', 'T-pro-it-2.0', 'deepseek'],
#     'красный': [43, 32, 35],
#     'желтый': [30, 38, 25],
#     'зеленый': [27, 30, 40]
# }
# df_perc = pd.DataFrame(perc_data).set_index('Модель')
#
# # Цветовая схема
# colors = {'красный': '#e63946', 'желтый': '#f4a261', 'зеленый': '#2a9d8f'}
#
# # Стиль оформления
# plt.style.use('seaborn-v0_8-darkgrid')
#
# # ===================== ГРАФИК 1: Абсолютные значения (группированные столбцы) + Проценты (stacked) =====================
# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
#
# # ---- Группированная диаграмма для абсолютных значений ----
# x = np.arange(len(df_abs.index))
# width = 0.25
# multiplier = 0
#
# for color_name, color_hex in colors.items():
#     offset = width * multiplier
#     bars = ax1.bar(x + offset, df_abs[color_name], width, label=color_name, color=color_hex)
#     # Подписи значений над столбцами
#     for bar in bars:
#         height = bar.get_height()
#         ax1.text(bar.get_x() + bar.get_width()/2., height + 0.5,
#                  f'{int(height)}', ha='center', va='bottom', fontsize=9)
#     multiplier += 1
#
# ax1.set_xlabel('Модель', fontsize=12)
# ax1.set_ylabel('Абсолютные значения', fontsize=12)
# ax1.set_title('Сравнение абсолютных значений по цветам', fontsize=14)
# ax1.set_xticks(x + width, df_abs.index, fontsize=11)
# ax1.legend(title='Цвет', loc='upper left')
# ax1.grid(axis='y', linestyle='--', alpha=0.7)
#
# # ---- Диаграмма с накоплением для процентных данных ----
# bottom = np.zeros(len(df_perc.index))
# for color_name, color_hex in colors.items():
#     bars = ax2.bar(df_perc.index, df_perc[color_name], bottom=bottom, label=color_name, color=color_hex)
#     # Подписи процентов внутри столбцов
#     for bar, val in zip(bars, df_perc[color_name]):
#         if val > 5:
#             ax2.text(bar.get_x() + bar.get_width()/2., bar.get_y() + val/2,
#                      f'{val}%', ha='center', va='center', fontsize=9, color='white', fontweight='bold')
#     bottom += df_perc[color_name]
#
# ax2.set_xlabel('Модель', fontsize=12)
# ax2.set_ylabel('Проценты (%)', fontsize=12)
# ax2.set_title('Процентное распределение цветов по моделям (100% stacked)', fontsize=14)
# ax2.set_xticklabels(df_perc.index, fontsize=11)
# ax2.legend(title='Цвет', loc='upper left')
# ax2.grid(axis='y', linestyle='--', alpha=0.7)
#
# plt.tight_layout()
# plt.show()
#
# # ===================== ГРАФИК 2: Круговые диаграммы для каждой модели (проценты) =====================
# fig2, axes = plt.subplots(1, 3, figsize=(15, 5))
# for i, model in enumerate(df_perc.index):
#     ax = axes[i]
#     values = df_perc.loc[model].values
#     labels = df_perc.columns
#     colors_pie = [colors[label] for label in labels]
#     wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%',
#                                       colors=colors_pie, startangle=90,
#                                       textprops={'fontsize': 10})
#     ax.set_title(model, fontsize=12)
#     for autotext in autotexts:
#         autotext.set_color('white')
#         autotext.set_fontweight('bold')
# fig2.suptitle('Распределение цветов по моделям', fontsize=16)
# plt.tight_layout()
# plt.show()

# =====================================сравнение итераций 1 и 2=====================================
# import pandas as pd
# import matplotlib.pyplot as plt
# import numpy as np
#
# # ===================== ДАННЫЕ =====================
# # ---- Первый Итерация (из предыдущего сообщения) ----
# abs_data1 = {
#     'Модель': ['qwen3-vl-30b-a3b-thinking', 'T-pro-it-2.0', 'deepseek-chat-v3-0324'],
#     'красный': [30, 19, 13],
#     'желтый': [13, 15, 28],
#     'зеленый': [17, 26, 19]
# }
# perc_data1 = {
#     'Модель': ['qwen3-vl-30b-a3b-thinking', 'T-pro-it-2.0', 'deepseek-chat-v3-0324'],
#     'красный': [50, 32, 22],
#     'желтый': [22, 25, 47],
#     'зеленый': [28, 43, 32]
# }
# df_abs1 = pd.DataFrame(abs_data1).set_index('Модель')
# df_perc1 = pd.DataFrame(perc_data1).set_index('Модель')
#
# # ---- Второй Итерация (новые данные) ----
# abs_data2 = {
#     'Модель': ['qwen3', 'T-pro-it-2.0', 'deepseek'],
#     'красный': [26, 19, 21],
#     'желтый': [18, 23, 15],
#     'зеленый': [16, 18, 24]
# }
# perc_data2 = {
#     'Модель': ['qwen3', 'T-pro-it-2.0', 'deepseek'],
#     'красный': [43, 32, 35],
#     'желтый': [30, 38, 25],
#     'зеленый': [27, 30, 40]
# }
# df_abs2 = pd.DataFrame(abs_data2).set_index('Модель')
# df_perc2 = pd.DataFrame(perc_data2).set_index('Модель')
#
# # Приводим названия моделей к единому формату для сравнения
# rename_map = {
#     'qwen3-vl-30b-a3b-thinking': 'qwen3',
#     'deepseek-chat-v3-0324': 'deepseek'
# }
# df_abs1.rename(index=rename_map, inplace=True)
# df_perc1.rename(index=rename_map, inplace=True)
# # Убедимся, что порядок моделей одинаков
# common_models = ['qwen3', 'T-pro-it-2.0', 'deepseek']
# df_abs1 = df_abs1.reindex(common_models)
# df_perc1 = df_perc1.reindex(common_models)
# df_abs2 = df_abs2.reindex(common_models)
# df_perc2 = df_perc2.reindex(common_models)
#
# # Цветовая схема
# colors = {'красный': '#e63946', 'желтый': '#f4a261', 'зеленый': '#2a9d8f'}
#
# # Стиль
# plt.style.use('seaborn-v0_8-darkgrid')
#
# # ===================== 1. Сравнение абсолютных значений =====================
# fig, axes = plt.subplots(1, 3, figsize=(16, 6), sharey=True)
# colors_list = list(colors.keys())
#
# for idx, color in enumerate(colors_list):
#     ax = axes[idx]
#     x = np.arange(len(common_models))
#     width = 0.35
#
#     val1 = df_abs1[color].values
#     val2 = df_abs2[color].values
#
#     bars1 = ax.bar(x - width / 2, val1, width, label='Итерация 1', color=colors[color], alpha=0.8)
#     bars2 = ax.bar(x + width / 2, val2, width, label='Итерация 2', color=colors[color], alpha=0.5, edgecolor='black')
#
#     # Подписи значений
#     for bar in bars1:
#         height = bar.get_height()
#         ax.text(bar.get_x() + bar.get_width() / 2., height + 0.5, f'{int(height)}', ha='center', va='bottom',
#                 fontsize=8)
#     for bar in bars2:
#         height = bar.get_height()
#         ax.text(bar.get_x() + bar.get_width() / 2., height + 0.5, f'{int(height)}', ha='center', va='bottom',
#                 fontsize=8)
#
#     ax.set_title(f'Цвет: {color}', fontsize=12)
#     ax.set_xticks(x, common_models, rotation=15)
#     ax.set_ylabel('Абсолютные значения')
#     ax.legend()
#     ax.grid(axis='y', linestyle='--', alpha=0.5)
#
# fig.suptitle('Сравнение абсолютных значений: Итерация 1 vs Итерация 2', fontsize=14)
# plt.tight_layout()
# plt.show()
#
# # ===================== 2. Сравнение процентных распределений (stacked bar для каждого набора рядом) =====================
# fig2, axes2 = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
#
# # Итерация 1 - stacked
# bottom1 = np.zeros(len(common_models))
# for color in colors_list:
#     bars = axes2[0].bar(common_models, df_perc1[color], bottom=bottom1, label=color, color=colors[color])
#     for bar, val in zip(bars, df_perc1[color]):
#         if val > 5:
#             axes2[0].text(bar.get_x() + bar.get_width() / 2., bar.get_y() + val / 2, f'{val}%',
#                           ha='center', va='center', fontsize=8, color='white', fontweight='bold')
#     bottom1 += df_perc1[color]
# axes2[0].set_title('Итерация 1 (проценты)')
# axes2[0].set_ylabel('Проценты (%)')
# axes2[0].legend()
# axes2[0].grid(axis='y', linestyle='--', alpha=0.5)
# axes2[0].set_xticklabels(common_models, rotation=15)
#
# # Итерация 2 - stacked
# bottom2 = np.zeros(len(common_models))
# for color in colors_list:
#     bars = axes2[1].bar(common_models, df_perc2[color], bottom=bottom2, label=color, color=colors[color])
#     for bar, val in zip(bars, df_perc2[color]):
#         if val > 5:
#             axes2[1].text(bar.get_x() + bar.get_width() / 2., bar.get_y() + val / 2, f'{val}%',
#                           ha='center', va='center', fontsize=8, color='white', fontweight='bold')
#     bottom2 += df_perc2[color]
# axes2[1].set_title('Итерация 2 (проценты)')
# axes2[1].legend()
# axes2[1].grid(axis='y', linestyle='--', alpha=0.5)
# axes2[1].set_xticklabels(common_models, rotation=15)
#
# fig2.suptitle('Сравнение процентных распределений по моделям', fontsize=14)
# plt.tight_layout()
# plt.show()
#
# # ===================== 3. График разницы (дельта) для абсолютных значений =====================
# delta_abs = df_abs2 - df_abs1  # набор2 - набор1 (положительная дельта = увеличение)
#
# fig3, ax3 = plt.subplots(figsize=(10, 6))
# x = np.arange(len(common_models))
# width = 0.25
# multiplier = 0
#
# for color in colors_list:
#     offset = width * multiplier
#     values = delta_abs[color].values
#     bars = ax3.bar(x + offset, values, width, label=color, color=colors[color])
#     for bar, val in zip(bars, values):
#         ax3.text(bar.get_x() + bar.get_width() / 2., bar.get_y() + (0.3 if val >= 0 else -0.8),
#                  f'{int(val)}', ha='center', va='bottom' if val >= 0 else 'top', fontsize=9)
#     multiplier += 1
#
# ax3.axhline(0, color='black', linewidth=0.8)
# ax3.set_xticks(x + width, common_models)
# ax3.set_xlabel('Модель')
# ax3.set_ylabel('Разница (Итерация 2 - Итерация 1)')
# ax3.set_title('Изменение абсолютных значений: второй итерации относительно первой')
# ax3.legend(title='Цвет')
# ax3.grid(axis='y', linestyle='--', alpha=0.7)
#
# plt.tight_layout()
# plt.show()


# =====================================ИТЕРАЦИЯ 1 (в разрезе индикаторов)=====================================

# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import seaborn as sns
#
# # ===================== ДАННЫЕ =====================
# criteria = [
#     "Отсутствие избыточных процедур",
#     "Оптимальный пакет документов",
#     "Наличие межведомственного взаимодействия",
#     "Электронная подача документов",
#     "Актуальность законодательства",
#     "Отсутствие дублирования требований",
#     "Понятность требований и условий",
#     "Возможность доработки пакета документов",
#     "Учет практики применения и востребованности",
#     "Приемлемые сроки осуществления процедур"
# ]
#
# # Данные в виде матрицы 10 строк x 9 столбцов
# data_matrix = [
#     [1, 1, 4, 5, 1, 0, 2, 2, 2],
#     [1, 1, 4, 3, 2, 1, 2, 2, 2],
#     [4, 2, 0, 3, 2, 1, 3, 3, 0],
#     [5, 0, 1, 4, 0, 2, 6, 0, 0],
#     [0, 0, 6, 2, 2, 2, 1, 3, 2],
#     [0, 2, 4, 1, 2, 3, 1, 4, 1],
#     [1, 4, 1, 0, 4, 2, 0, 5, 1],
#     [4, 1, 1, 6, 0, 0, 5, 1, 0],
#     [0, 0, 6, 0, 1, 5, 0, 3, 3],
#     [0, 2, 4, 3, 1, 2, 0, 4, 2]
# ]
#
# models = ['qwen3', 't-pro', 'deepseek']
# colors = ['зеленый', 'желтый', 'красный']
# color_map = {
#     'зеленый': '#2a9d8f',  # тёплый зелёный
#     'желтый': '#f4a261',  # золотисто-жёлтый
#     'красный': '#e63946'  # ярко-красный
# }
#
# # Создаём DataFrame с мультииндексом
# column_tuples = [(model, color) for model in models for color in colors]
# df = pd.DataFrame(data_matrix, index=criteria, columns=pd.MultiIndex.from_tuples(column_tuples))
#
# # ===================== 1. ТЕПЛОВАЯ КАРТА =====================
# plt.figure(figsize=(12, 8))
# sns.heatmap(df, annot=True, fmt='d', cmap='YlGnBu', linewidths=0.5, cbar_kws={'label': 'Значение'})
# plt.title('Тепловая карта оценок по критериям, моделям и цветам', fontsize=14)
# plt.xlabel('Модель / Цвет')
# plt.ylabel('Критерии')
# plt.xticks(rotation=45, ha='right')
# plt.tight_layout()
# plt.show()
#
# # ===================== 2. ГРУППИРОВАННЫЕ СТОЛБЦЫ ДЛЯ КАЖДОЙ МОДЕЛИ =====================
# fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
#
# for idx, model in enumerate(models):
#     ax = axes[idx]
#     model_df = df[model]
#     x = np.arange(len(criteria))
#     width = 0.25
#     offsets = [-width, 0, width]
#
#     for i, color in enumerate(colors):
#         values = model_df[color].values
#         bars = ax.bar(x + offsets[i], values, width,
#                       label=color, color=color_map[color])
#         # Подписи значений
#         for bar, val in zip(bars, values):
#             if val > 0:
#                 ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.2,
#                         str(val), ha='center', va='bottom', fontsize=8)
#
#     ax.set_title(f'Модель: {model}', fontsize=12)
#     ax.set_xticks(x)
#     ax.set_xticklabels(criteria, rotation=45, ha='right', fontsize=9)
#     ax.set_ylabel('Значение')
#     ax.legend(title='Цвет')
#     ax.grid(axis='y', linestyle='--', alpha=0.5)
#
# fig.suptitle('Сравнение цветовых оценок по критериям для каждой модели', fontsize=14)
# plt.tight_layout()
# plt.show()
#
# # ===================== 3. STACKED BAR (процентное распределение) =====================
# fig2, axes2 = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
#
# for idx, model in enumerate(models):
#     ax = axes2[idx]
#     model_df = df[model]
#     # Нормализация по строкам (сумма цветов = 100%)
#     row_sums = model_df.sum(axis=1)
#     normalized = model_df.div(row_sums, axis=0) * 100
#
#     bottom = np.zeros(len(criteria))
#     for color in colors:
#         values = normalized[color].values
#         bars = ax.bar(criteria, values, bottom=bottom,
#                       label=color, color=color_map[color])
#         for bar, val in zip(bars, values):
#             if val > 5:
#                 ax.text(bar.get_x() + bar.get_width() / 2., bar.get_y() + val / 2,
#                         f'{val:.0f}%', ha='center', va='center', fontsize=7, color='white')
#         bottom += values
#
#     ax.set_title(f'Модель: {model} (проценты внутри критерия)')
#     ax.set_xticklabels(criteria, rotation=45, ha='right', fontsize=9)
#     ax.set_ylabel('Проценты (%)')
#     ax.legend(title='Цвет')
#     ax.set_ylim(0, 100)
#     ax.grid(axis='y', linestyle='--', alpha=0.5)
#
# fig2.suptitle('Доля каждого цвета в общем балле по критерию (внутри модели)', fontsize=14)
# plt.tight_layout()
# plt.show()



# =====================================ИТЕРАЦИЯ 2 (в разрезе индикаторов)=====================================
# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import seaborn as sns
#
# # ===================== НОВЫЕ ДАННЫЕ =====================
# criteria = [
#     "Отсутствие избыточных процедур",
#     "Оптимальный пакет документов",
#     "Наличие межведомственного взаимодействия",
#     "Электронная подача документов",
#     "Актуальность законодательства",
#     "Отсутствие дублирования требований",
#     "Понятность требований и условий",
#     "Возможность доработки пакета документов",
#     "Учет практики применения и востребованности",
#     "Приемлемые сроки осуществления процедур"
# ]
#
# # Матрица 10 строк x 9 столбцов (порядок: qwen3_зел, qwen3_желт, qwen3_красн, t-pro_зел, t-pro_желт, t-pro_красн, deepseek_зел, deepseek_желт, deepseek_красн)
# data_matrix = [
#     [0, 0, 6, 0, 2, 4, 2, 0, 4],
#     [0, 1, 5, 3, 1, 2, 2, 2, 2],
#     [3, 1, 2, 2, 3, 1, 4, 1, 1],
#     [5, 1, 0, 4, 1, 1, 5, 1, 0],
#     [0, 2, 4, 2, 2, 2, 3, 1, 2],
#     [1, 2, 3, 1, 3, 2, 1, 1, 4],
#     [1, 4, 1, 2, 4, 0, 1, 3, 2],
#     [5, 1, 0, 3, 1, 2, 4, 1, 1],
#     [0, 2, 4, 0, 2, 4, 0, 2, 4],
#     [1, 4, 1, 1, 4, 1, 2, 3, 1]
# ]
#
# models = ['qwen3', 't-pro', 'deepseek']
# colors = ['зеленый', 'желтый', 'красный']
# color_map = {
#     'зеленый': '#2a9d8f',
#     'желтый': '#f4a261',
#     'красный': '#e63946'
# }
#
# # Создаём DataFrame с мультииндексом
# column_tuples = [(model, color) for model in models for color in colors]
# df = pd.DataFrame(data_matrix, index=criteria, columns=pd.MultiIndex.from_tuples(column_tuples))
#
# # ===================== 1. ТЕПЛОВАЯ КАРТА =====================
# plt.figure(figsize=(12, 8))
# sns.heatmap(df, annot=True, fmt='d', cmap='YlGnBu', linewidths=0.5, cbar_kws={'label': 'Значение'})
# plt.title('Тепловая карта оценок (новые данные)', fontsize=14)
# plt.xlabel('Модель / Цвет')
# plt.ylabel('Критерии')
# plt.xticks(rotation=45, ha='right')
# plt.tight_layout()
# plt.show()
#
# # ===================== 2. ГРУППИРОВАННЫЕ СТОЛБЦЫ ДЛЯ КАЖДОЙ МОДЕЛИ =====================
# fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
#
# for idx, model in enumerate(models):
#     ax = axes[idx]
#     model_df = df[model]
#     x = np.arange(len(criteria))
#     width = 0.25
#     offsets = [-width, 0, width]
#
#     for i, color in enumerate(colors):
#         values = model_df[color].values
#         bars = ax.bar(x + offsets[i], values, width,
#                       label=color, color=color_map[color])
#         for bar, val in zip(bars, values):
#             if val > 0:
#                 ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + 0.2,
#                         str(val), ha='center', va='bottom', fontsize=8)
#
#     ax.set_title(f'Модель: {model}', fontsize=12)
#     ax.set_xticks(x)
#     ax.set_xticklabels(criteria, rotation=45, ha='right', fontsize=9)
#     ax.set_ylabel('Значение')
#     ax.legend(title='Цвет')
#     ax.grid(axis='y', linestyle='--', alpha=0.5)
#
# fig.suptitle('Сравнение цветовых оценок по критериям (новые данные)', fontsize=14)
# plt.tight_layout()
# plt.show()
#
# # ===================== 3. STACKED BAR (процентное распределение) =====================
# fig2, axes2 = plt.subplots(1, 3, figsize=(18, 6), sharey=True)
#
# for idx, model in enumerate(models):
#     ax = axes2[idx]
#     model_df = df[model]
#     row_sums = model_df.sum(axis=1)
#     normalized = model_df.div(row_sums, axis=0) * 100
#
#     bottom = np.zeros(len(criteria))
#     for color in colors:
#         values = normalized[color].values
#         bars = ax.bar(criteria, values, bottom=bottom,
#                       label=color, color=color_map[color])
#         for bar, val in zip(bars, values):
#             if val > 5:
#                 ax.text(bar.get_x() + bar.get_width() / 2., bar.get_y() + val / 2,
#                         f'{val:.0f}%', ha='center', va='center', fontsize=7, color='white')
#         bottom += values
#
#     ax.set_title(f'Модель: {model} (проценты внутри критерия)')
#     ax.set_xticklabels(criteria, rotation=45, ha='right', fontsize=9)
#     ax.set_ylabel('Проценты (%)')
#     ax.legend(title='Цвет')
#     ax.set_ylim(0, 100)
#     ax.grid(axis='y', linestyle='--', alpha=0.5)
#
# fig2.suptitle('Доля каждого цвета в общем балле по критерию (новые данные)', fontsize=14)
# plt.tight_layout()
# plt.show()


# =====================================сравнение итераций 1 и 2 (в разрезе индикаторов)=====================================


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ===================== СТАРЫЕ ДАННЫЕ (из первого сообщения с таблицей) =====================
criteria = [
    "Отсутствие избыточных процедур",
    "Оптимальный пакет документов",
    "Наличие межведомственного взаимодействия",
    "Электронная подача документов",
    "Актуальность законодательства",
    "Отсутствие дублирования требований",
    "Понятность требований и условий",
    "Возможность доработки пакета документов",
    "Учет практики применения и востребованности",
    "Приемлемые сроки осуществления процедур"
]

# Старый набор (old) – значения из таблицы, где были 1,1,4,5,1,0,2,2,2 и т.д.
old_matrix = [
    [1, 1, 4, 5, 1, 0, 2, 2, 2],
    [1, 1, 4, 3, 2, 1, 2, 2, 2],
    [4, 2, 0, 3, 2, 1, 3, 3, 0],
    [5, 0, 1, 4, 0, 2, 6, 0, 0],
    [0, 0, 6, 2, 2, 2, 1, 3, 2],
    [0, 2, 4, 1, 2, 3, 1, 4, 1],
    [1, 4, 1, 0, 4, 2, 0, 5, 1],
    [4, 1, 1, 6, 0, 0, 5, 1, 0],
    [0, 0, 6, 0, 1, 5, 0, 3, 3],
    [0, 2, 4, 3, 1, 2, 0, 4, 2]
]

# Новые данные (new) – из последнего сообщения
new_matrix = [
    [0, 0, 6, 0, 2, 4, 2, 0, 4],
    [0, 1, 5, 3, 1, 2, 2, 2, 2],
    [3, 1, 2, 2, 3, 1, 4, 1, 1],
    [5, 1, 0, 4, 1, 1, 5, 1, 0],
    [0, 2, 4, 2, 2, 2, 3, 1, 2],
    [1, 2, 3, 1, 3, 2, 1, 1, 4],
    [1, 4, 1, 2, 4, 0, 1, 3, 2],
    [5, 1, 0, 3, 1, 2, 4, 1, 1],
    [0, 2, 4, 0, 2, 4, 0, 2, 4],
    [0, 2, 4, 3, 1, 2, 0, 4, 2]
    # последняя строка из новой таблицы: Приемлемые сроки... 1,4,1,1,4,1,2,3,1? Внимание: в вашей новой таблице последняя строка: "Приемлемые сроки осуществления процедур 1 4 1 1 4 1 2 3 1". Исправляю.
    # Нужно сверить: из последнего сообщения: "Приемлемые сроки осуществления процедур 1 4 1 1 4 1 2 3 1". Значит, последний массив должен быть [1,4,1, 1,4,1, 2,3,1].
]

# Исправляю последнюю строку согласно новой таблице:
new_matrix[9] = [1, 4, 1, 1, 4, 1, 2, 3, 1]

models = ['qwen3', 't-pro', 'deepseek']
colors = ['зеленый', 'желтый', 'красный']
color_map = {'зеленый': '#2a9d8f', 'желтый': '#f4a261', 'красный': '#e63946'}

# Создаём DataFrame для старого и нового наборов
column_tuples = [(model, color) for model in models for color in colors]
df_old = pd.DataFrame(old_matrix, index=criteria, columns=pd.MultiIndex.from_tuples(column_tuples))
df_new = pd.DataFrame(new_matrix, index=criteria, columns=pd.MultiIndex.from_tuples(column_tuples))

# Разница: новое - старое
df_diff = df_new - df_old

# ===================== 1. ТЕПЛОВАЯ КАРТА РАЗНИЦЫ =====================
plt.figure(figsize=(12, 8))
# Используем дивергирующую цветовую карту: красный (отрицательные) -> белый -> синий (положительные)
sns.heatmap(df_diff, annot=True, fmt='d', cmap='RdBu_r', center=0,
            linewidths=0.5, cbar_kws={'label': 'Разница (new - old)'})
plt.title('Тепловая карта разницы между новым и старым набором данных', fontsize=14)
plt.xlabel('Модель / Цвет')
plt.ylabel('Критерии')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()

# ===================== 2. ГРУППИРОВАННЫЕ СТОЛБЦЫ РАЗНИЦЫ ДЛЯ КАЖДОЙ МОДЕЛИ =====================
fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=True)

for idx, model in enumerate(models):
    ax = axes[idx]
    diff_model = df_diff[model]  # DataFrame (10 критериев x 3 цвета)
    x = np.arange(len(criteria))
    width = 0.25
    offsets = [-width, 0, width]

    for i, color in enumerate(colors):
        values = diff_model[color].values
        bars = ax.bar(x + offsets[i], values, width,
                      label=color, color=color_map[color])
        # Подписываем значение над столбцом
        for bar, val in zip(bars, values):
            if val != 0:
                ax.text(bar.get_x() + bar.get_width() / 2., bar.get_height() + (0.2 if val > 0 else -0.5),
                        f'{int(val)}', ha='center', va='bottom' if val > 0 else 'top', fontsize=8)

    ax.axhline(0, color='black', linewidth=0.8)
    ax.set_title(f'Модель: {model} (разница new - old)', fontsize=12)
    ax.set_xticks(x)
    ax.set_xticklabels(criteria, rotation=45, ha='right', fontsize=9)
    ax.set_ylabel('Разница значений')
    ax.legend(title='Цвет')
    ax.grid(axis='y', linestyle='--', alpha=0.5)

fig.suptitle('Изменение значений по критериям и цветам (новые данные минус старые)', fontsize=14)
plt.tight_layout()
plt.show()

# ===================== (ДОПОЛНИТЕЛЬНО) СРАВНЕНИЕ ПРОЦЕНТНЫХ STACKED BAR =====================
# Построим для старого и нового наборов stacked bar проценты рядом, чтобы увидеть изменение структуры.
fig2, axes2 = plt.subplots(2, 3, figsize=(18, 10))  # 2 строки (old, new), 3 колонки (модели)

for row, (df_data, title) in enumerate([(df_old, 'Старый набор'), (df_new, 'Новый набор')]):
    for idx, model in enumerate(models):
        ax = axes2[row, idx]
        model_df = df_data[model]
        row_sums = model_df.sum(axis=1)
        normalized = model_df.div(row_sums, axis=0) * 100

        bottom = np.zeros(len(criteria))
        for color in colors:
            values = normalized[color].values
            bars = ax.bar(criteria, values, bottom=bottom,
                          label=color, color=color_map[color])
            if row == 0:  # только для старого набора подпишем проценты (чтобы не загромождать)
                for bar, val in zip(bars, values):
                    if val > 8:
                        ax.text(bar.get_x() + bar.get_width() / 2., bar.get_y() + val / 2,
                                f'{val:.0f}%', ha='center', va='center', fontsize=6, color='white')
            bottom += values
        ax.set_title(f'{title} – {model}')
        if idx == 0:
            ax.set_ylabel('Проценты (%)')
        ax.set_xticklabels(criteria, rotation=45, ha='right', fontsize=8)
        ax.set_ylim(0, 100)
        if row == 0 and idx == 0:
            ax.legend(title='Цвет', loc='upper right')
        ax.grid(axis='y', linestyle='--', alpha=0.3)

fig2.suptitle('Сравнение процентного распределения цветов: старый vs новый набор', fontsize=16)
plt.tight_layout()
plt.show()