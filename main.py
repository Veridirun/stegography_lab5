from stego_bmp import *
from tardos import *
import sys
import numpy as np
import matplotlib.pyplot as plt

def sample_numbers_v2(n, k):
    if k > n:
        raise ValueError("k не может быть больше n")
    
    numbers = list(range(0, n))
    result = []
    while k > 0:
        choice = random.randint(0, len(numbers)-1)
        result.append(numbers[choice])
        numbers.remove(numbers[choice])
        k-=1

    return result

def analyze_tardos_parameters(n=10, eps=0.1, c_range=range(2, 9)):
    c_values = []
    z_values = []
    code_length_values = []
    
    for c in c_range:
        try:
            # Создаем и строим код Тардоса для текущего c
            tardos = Tardos(n, c, eps)
            tardos.BuildCode()
            
            # Сохраняем результаты
            c_values.append(c)
            z_values.append(tardos.Z)
            code_length_values.append(tardos.CodeLength)
            
            print(f"c={c}: Z={tardos.Z:.4f}, CodeLength={tardos.CodeLength}")
            
        except Exception as e:
            print(f"Ошибка для c={c}: {e}")
            continue
    
    # Создаем фигуру с двумя подграфиками
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # График 1: Зависимость Z от c
    ax1.plot(c_values, z_values, 'bo-', linewidth=2, markersize=8, label='Z(c)')
    ax1.set_xlabel('Размер коалиции c', fontsize=12)
    ax1.set_ylabel('Максимальный вес коалиции Z', fontsize=12)
    ax1.set_title(f'Зависимость Z от размера коалиции\n(n={n}, ε={eps})', fontsize=14)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # Добавляем значения на график
    for i, (c_val, z_val) in enumerate(zip(c_values, z_values)):
        ax1.annotate(f'{z_val:.3f}', (c_val, z_val), 
                    textcoords="offset points", xytext=(0,10), 
                    ha='center', fontsize=9)
    
    # График 2: Зависимость CodeLength от c
    ax2.plot(c_values, code_length_values, 'rs-', linewidth=2, markersize=8, label='CodeLength(c)')
    ax2.set_xlabel('Размер коалиции c', fontsize=12)
    ax2.set_ylabel('Длина кода CodeLength', fontsize=12)
    ax2.set_title(f'Зависимость длины кода от размера коалиции\n(n={n}, ε={eps})', fontsize=14)
    ax2.grid(True, alpha=0.3)
    ax2.legend()
    
    # Добавляем значения на график
    for i, (c_val, len_val) in enumerate(zip(c_values, code_length_values)):
        ax2.annotate(f'{len_val}', (c_val, len_val), 
                    textcoords="offset points", xytext=(0,10), 
                    ha='center', fontsize=9)
    
    plt.tight_layout()
    plt.show()

def run_experiment(c, c_real, n_trials=100):
    """
    Запускает n_trials испытаний для заданных c и c_real
    Возвращает средний процент правильно обнаруженных пользователей
    """
    n = 20  # количество пользователей 
    eps = 0.1  

    probabilities = []
    
    for _ in range(n_trials):
        tardos = Tardos(n, c, eps)
        tardos.BuildCode()
        
        coalition = sample_numbers_v2(n, c_real)
        y = tardos.Collide(coalition)
        prediction = tardos.Detect(y, c)
        
        prob = calc_correct(coalition, prediction)
        probabilities.append(prob)
    
    return np.mean(probabilities)

def build_hists():
    c_fixed_1 = 3
    c_real_range_1 = range(3, 10)  
    
    c_fixed_2 = 5
    c_real_range_2 = range(3, 10)  
    
    n_trials = 100
    
    print("Запуск экспериментов...")
    print("=" * 60)
    
    # Первый эксперимент
    results_1 = []
    print(f"\nЭксперимент 1: c = {c_fixed_1}")
    for c_real in c_real_range_1:
        mean_prob = run_experiment(c_fixed_1, c_real, n_trials)
        results_1.append(mean_prob)
        print(f"  c_real = {c_real}: средняя вероятность = {mean_prob:.2f}%")
    
    # Второй эксперимент
    results_2 = []
    print(f"\nЭксперимент 2: c = {c_fixed_2}")
    for c_real in c_real_range_2:
        mean_prob = run_experiment(c_fixed_2, c_real, n_trials)
        results_2.append(mean_prob)
        print(f"  c_real = {c_real}: средняя вероятность = {mean_prob:.2f}%")
    
    # Построение гистограмм
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    # Первая гистограмма
    x_pos = np.arange(len(c_real_range_1))
    bars1 = ax1.bar(x_pos, results_1, color='skyblue', edgecolor='black')
    ax1.set_xlabel('Реальный размер коалиции (c_real)', fontsize=12)
    ax1.set_ylabel('Средний процент', fontsize=12)
    ax1.set_title(f'Гистограмма 1: c = {c_fixed_1}', fontsize=14, pad=20)
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels([f'c_real={x}' for x in c_real_range_1])
    ax1.set_ylim([0, 100])
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Добавление значений на столбцы
    for i, (bar, val) in enumerate(zip(bars1, results_1)):
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f'{val:.1f}%', ha='center', va='bottom', fontsize=10)
    
    # Вторая гистограмма
    bars2 = ax2.bar(x_pos, results_2, color='lightcoral', edgecolor='black')
    ax2.set_xlabel('Реальный размер коалиции (c_real)', fontsize=12)
    ax2.set_ylabel('Средний процент', fontsize=12)
    ax2.set_title(f'Гистограмма 2: c = {c_fixed_2}', fontsize=14, pad=20)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels([f'c_real={x}' for x in c_real_range_2])
    ax2.set_ylim([0, 100])
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Добавление значений на столбцы
    for i, (bar, val) in enumerate(zip(bars2, results_2)):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f'{val:.1f}%', ha='center', va='bottom', fontsize=10)
    
    plt.tight_layout()
    plt.show()


def calc_correct(real_coalition, prediction):
    error = 0
    correct = 0

    for user in real_coalition:
        if user not in prediction:
            error += 1
        else: 
            correct += 1

    for user in prediction:
        if user not in real_coalition:
            error += 1

    return correct/(correct+error) * 100


def main():
    # --- Настройки ---
    input_path = "1.bmp"                  # исходное изображение
    output_embedded = "stego.bmp"
    message_file = "message.txt"          
    k = 1                                 # номер битовой плоскости
    
    # with open(message_file, "r", encoding="utf-8") as f:
    #     text = f.read()
    #     text = text[:32768]

    # #  Загрузка изображения
    # img = read_image(input_path)
    # bits = text_to_bits(text)

    # stego_img, written = embed_message(img, k, bits)
    # save_image(stego_img, output_embedded)

    # extracted_bits = extract_message(stego_img, k, len(bits))
    # recovered_text = bits_to_text(extracted_bits)
    # print(recovered_text)


    n = 10 # кол-во пользователей
    c = 2 # предполагаемый размер коалиции
    c_real = 4 # настоящий размер коалиции
    eps = 0.1

    tardos = Tardos(n,c,eps)
    tardos.BuildCode()
    tardos.Info()
    
    coalition = sample_numbers_v2(n, c_real)

    y = tardos.Collide(coalition)
    prediction = tardos.Detect(y, c)
    
    print(f"{coalition} and {prediction}")
    print(calc_correct(coalition, prediction))


if __name__ == "__main__":
    analyze_tardos_parameters(n=10, eps=0.1, c_range=range(2, 9))
    build_hists()
    # main()
