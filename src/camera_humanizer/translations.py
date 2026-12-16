"""Interface translations: Japanese, Korean and Portuguese.

English is the source language. Every entry maps an English string to its
(Japanese, Korean, Portuguese) translation. Portuguese is written in
Brazilian Portuguese and is used for both pt_BR and pt_PT.

Placeholders such as ``{}`` or ``{start}`` must be kept as they are.
To improve a translation, edit the text here; see docs/TRANSLATING.md.
"""

from __future__ import annotations

LOCALES = {
    "ja": ("ja_JP",),
    "ko": ("ko_KR",),
    "pt": ("pt_BR", "pt_PT"),
}

# Blender looks strings up by (context, text). Labels use the default
# context "*"; operator names in buttons use "Operator". Blender's own
# translations win in those contexts, so a word Blender already translates
# differently (such as "About") uses the add-on's own context instead.
_CONTEXTS = ("*", "Operator")
CONTEXT = "CameraHumanizer"
OWN_CONTEXT = {"About"}

# English: (Japanese, Korean, Portuguese)
MESSAGES: dict[str, tuple[str, str, str]] = {
    # --- Panels and sections -------------------------------------------------
    "Presets": ("プリセット", "프리셋", "Predefinições"),
    "Hand Tremor": ("手ぶれ", "손떨림", "Tremor das Mãos"),
    "Drift": ("ドリフト", "드리프트", "Deriva"),
    "Breathing": ("呼吸", "호흡", "Respiração"),
    "Energy Variation": ("エネルギーの変化", "에너지 변화", "Variação de Energia"),
    "Axis Variation": ("軸ごとの変化", "축별 변화", "Variação por Eixo"),
    "Music Sync (MIDI)": ("音楽同期 (MIDI)", "음악 동기화 (MIDI)", "Sincronia Musical (MIDI)"),
    "Advanced": ("詳細設定", "고급", "Avançado"),
    "About": ("この拡張機能について", "정보", "Sobre"),

    # --- Main panel -----------------------------------------------------------
    "Camera": ("カメラ", "카메라", "Câmera"),
    "The camera that gets the hand-held motion": (
        "手持ちモーションを加えるカメラ",
        "핸드헬드 모션을 적용할 카메라",
        "A câmera que recebe o movimento de câmera na mão",
    ),
    "Use Scene Frame Range": (
        "シーンのフレーム範囲を使用",
        "씬 프레임 범위 사용",
        "Usar Faixa de Quadros da Cena",
    ),
    "Animate the scene's whole frame range. Turn off to choose the frames yourself": (
        "シーンのフレーム範囲全体をアニメーションします。オフにするとフレームを自分で指定できます",
        "씬의 전체 프레임 범위에 애니메이션을 적용합니다. 끄면 프레임을 직접 지정할 수 있습니다",
        "Anima toda a faixa de quadros da cena. Desligue para escolher os quadros você mesmo",
    ),
    "Frames {start} to {end}": (
        "フレーム {start} 〜 {end}",
        "프레임 {start} ~ {end}",
        "Quadros {start} a {end}",
    ),
    "Start": ("開始", "시작", "Início"),
    "First frame that gets hand-held motion": (
        "手持ちモーションを加える最初のフレーム",
        "핸드헬드 모션을 적용할 첫 프레임",
        "Primeiro quadro que recebe o movimento de câmera na mão",
    ),
    "End": ("終了", "종료", "Fim"),
    "Last frame that gets hand-held motion (included)": (
        "手持ちモーションを加える最後のフレーム (このフレームも含む)",
        "핸드헬드 모션을 적용할 마지막 프레임 (포함)",
        "Último quadro que recebe o movimento de câmera na mão (incluído)",
    ),
    "Strength": ("強さ", "강도", "Força"),
    "Scales every movement at once. 1 uses the amounts below as they are, 2 doubles them, 0.5 halves them": (
        "すべての動きをまとめて拡大縮小します。1 は下の設定値そのまま、2 は2倍、0.5 は半分です",
        "모든 움직임을 한 번에 조절합니다. 1은 아래 값 그대로, 2는 두 배, 0.5는 절반입니다",
        "Ajusta todos os movimentos de uma vez. 1 usa os valores abaixo como estão, 2 os dobra, 0,5 os reduz à metade",
    ),
    "Generate Hand-Held Motion": (
        "手持ちモーションを生成",
        "핸드헬드 모션 생성",
        "Gerar Câmera na Mão",
    ),
    "Add hand-held motion to the camera. Its own animation and settings are kept, and generating again replaces the previous take in the same frame range": (
        "カメラに手持ちモーションを加えます。カメラ自体のアニメーションと設定はそのまま残り、もう一度生成すると同じフレーム範囲の前のテイクが置き換えられます",
        "카메라에 핸드헬드 모션을 추가합니다. 카메라 자체의 애니메이션과 설정은 그대로 유지되며, 다시 생성하면 같은 프레임 범위의 이전 테이크가 교체됩니다",
        "Adiciona movimento de câmera na mão. A animação e os ajustes da própria câmera são mantidos, e gerar de novo substitui a tomada anterior na mesma faixa de quadros",
    ),
    "Remove Hand-Held Motion": (
        "手持ちモーションを削除",
        "핸드헬드 모션 제거",
        "Remover Câmera na Mão",
    ),
    "Remove the hand-held motion and the helper object, and put the camera back exactly as it was (position, parent and depth of field)": (
        "手持ちモーションとヘルパーオブジェクトを削除し、カメラを元の状態 (位置、親、被写界深度) に正確に戻します",
        "핸드헬드 모션과 도우미 오브젝트를 제거하고 카메라를 원래 상태(위치, 부모, 피사계 심도)로 정확히 되돌립니다",
        "Remove o movimento de câmera na mão e o objeto auxiliar, e devolve a câmera exatamente como estava (posição, pai e profundidade de campo)",
    ),
    "Use Scene Camera": ("シーンのカメラを使用", "씬 카메라 사용", "Usar Câmera da Cena"),
    "Pick the active object if it is a camera, otherwise the scene's camera": (
        "アクティブオブジェクトがカメラならそれを、そうでなければシーンのカメラを選びます",
        "활성 오브젝트가 카메라이면 그것을, 아니면 씬 카메라를 선택합니다",
        "Escolhe o objeto ativo se for uma câmera; caso contrário, a câmera da cena",
    ),

    # --- Status box -------------------------------------------------------------
    "Choose the camera to animate": (
        "アニメーションするカメラを選んでください",
        "애니메이션할 카메라를 선택하세요",
        "Escolha a câmera que será animada",
    ),
    "Hand-held motion is on": (
        "手持ちモーションが適用されています",
        "핸드헬드 모션이 적용되어 있습니다",
        "O movimento de câmera na mão está ativo",
    ),
    "Helper object: {}": ("ヘルパーオブジェクト: {}", "도우미 오브젝트: {}", "Objeto auxiliar: {}"),
    "No hand-held motion yet": (
        "まだ手持ちモーションはありません",
        "아직 핸드헬드 모션이 없습니다",
        "Ainda sem movimento de câmera na mão",
    ),
    'Constraint "{}" controls the rotation.': (
        "コンストレイント「{}」が回転を制御しています。",
        "\"{}\" 제약이 회전을 제어하고 있습니다.",
        "A restrição \"{}\" controla a rotação.",
    ),
    "The rotation shake will not be visible.": (
        "回転の揺れは表示されません。",
        "회전 흔들림은 보이지 않습니다.",
        "O tremor de rotação não ficará visível.",
    ),
    "Depth of Field is off on this camera.": (
        "このカメラの被写界深度はオフです。",
        "이 카메라의 피사계 심도가 꺼져 있습니다.",
        "A profundidade de campo está desligada nesta câmera.",
    ),
    "Aperture and focus pulses will be skipped.": (
        "絞りとフォーカスのパルスは適用されません。",
        "조리개와 초점 펄스는 건너뜁니다.",
        "Os pulsos de abertura e de foco serão ignorados.",
    ),

    # --- Layers -------------------------------------------------------------
    "Position (mm)": ("位置 (mm)", "위치 (mm)", "Posição (mm)"),
    "Rotation (°)": ("回転 (°)", "회전 (°)", "Rotação (°)"),
    "Speed (Hz)": ("速さ (Hz)", "속도 (Hz)", "Velocidade (Hz)"),
    "How far the camera moves, in millimetres": (
        "カメラが動く距離 (ミリメートル)",
        "카메라가 움직이는 거리 (밀리미터)",
        "Quanto a câmera se desloca, em milímetros",
    ),
    "How far the camera turns, in degrees": (
        "カメラが回転する角度 (度)",
        "카메라가 회전하는 각도 (도)",
        "Quanto a câmera gira, em graus",
    ),
    "Small, fast shake of the hands holding the camera": (
        "カメラを持つ手の小さく速い揺れ",
        "카메라를 든 손의 작고 빠른 떨림",
        "Tremor pequeno e rápido das mãos que seguram a câmera",
    ),
    "How fast it shakes, in movements per second": (
        "揺れの速さ (1秒あたりの動きの回数)",
        "떨림의 빠르기 (초당 움직임 횟수)",
        "A rapidez do tremor, em movimentos por segundo",
    ),
    "Slow wandering of the framing, like an operator who can't hold perfectly still": (
        "完全には静止できない撮影者のような、構図のゆっくりとしたずれ",
        "완벽하게 가만히 있지 못하는 촬영자처럼 구도가 천천히 흘러가는 움직임",
        "Deslocamento lento do enquadramento, como um operador que não consegue ficar totalmente parado",
    ),
    "How fast it drifts, in movements per second": (
        "ずれの速さ (1秒あたりの動きの回数)",
        "드리프트의 빠르기 (초당 움직임 횟수)",
        "A rapidez da deriva, em movimentos por segundo",
    ),
    "The operator's breathing: a gentle rise and fall that always follows gravity": (
        "撮影者の呼吸による、常に重力の方向に沿ったゆるやかな上下の動き",
        "촬영자의 호흡으로 생기는, 항상 중력 방향을 따르는 부드러운 오르내림",
        "A respiração do operador: um sobe e desce suave que sempre segue a gravidade",
    ),
    "How far the camera rises and falls, in millimetres": (
        "カメラが上下する距離 (ミリメートル)",
        "카메라가 오르내리는 거리 (밀리미터)",
        "Quanto a câmera sobe e desce, em milímetros",
    ),
    "How much the breath tilts the camera through the arms, in degrees": (
        "呼吸が腕を通してカメラを傾ける角度 (度)",
        "호흡이 팔을 통해 카메라를 기울이는 각도 (도)",
        "Quanto a respiração inclina a câmera através dos braços, em graus",
    ),
    "Breaths per Minute": ("1分あたりの呼吸数", "분당 호흡 수", "Respirações por Minuto"),
    "Breathing rate. About 12-20 at rest, higher after effort": (
        "呼吸の速さ。安静時はおよそ 12〜20、運動後はそれ以上",
        "호흡 속도. 안정 시 약 12~20, 운동 후에는 더 높습니다",
        "Ritmo da respiração. Cerca de 12-20 em repouso, mais depois de esforço",
    ),
    "Makes the whole motion grow and calm down over time, so it never feels like a loop": (
        "動き全体が時間とともに強まったり静まったりし、ループのように感じさせません",
        "전체 움직임이 시간에 따라 커졌다 잦아들어 반복처럼 느껴지지 않습니다",
        "Faz o movimento todo crescer e se acalmar com o tempo, para nunca parecer um loop",
    ),
    "Amount": ("量", "양", "Quantidade"),
    "How much the energy changes. 0 = constant, 1 = from still to double": (
        "エネルギーの変化量。0 = 一定、1 = 静止から2倍まで",
        "에너지 변화량. 0 = 일정, 1 = 정지부터 두 배까지",
        "Quanto a energia muda. 0 = constante, 1 = de parado até o dobro",
    ),
    "Cycle (s)": ("周期 (秒)", "주기 (초)", "Ciclo (s)"),
    "Rough time, in seconds, between calm and energetic moments": (
        "静かな瞬間と激しい瞬間のおおよその間隔 (秒)",
        "차분한 순간과 활발한 순간 사이의 대략적인 시간 (초)",
        "Tempo aproximado, em segundos, entre momentos calmos e enérgicos",
    ),
    "Lets each direction calm down and wake up on its own, so the shake is never the same on every axis": (
        "各方向が個別に静まったり動き出したりするため、揺れがすべての軸で同じになりません",
        "각 방향이 따로 잦아들고 다시 움직여서 모든 축의 흔들림이 같아지지 않습니다",
        "Cada direção se acalma e se agita por conta própria, para que o tremor nunca seja igual em todos os eixos",
    ),
    "Calmest Level": ("最も静かなレベル", "가장 잔잔한 수준", "Nível Mais Calmo"),
    "How quiet an axis can get, as a share of its full amount. 0 = it can stop completely, 1 = always full": (
        "軸がどこまで静かになれるか (最大量に対する割合)。0 = 完全に止まることがある、1 = 常に最大",
        "축이 얼마나 잔잔해질 수 있는지 (최대량 대비 비율). 0 = 완전히 멈출 수 있음, 1 = 항상 최대",
        "O quanto um eixo pode se acalmar, como fração do valor total. 0 = pode parar por completo, 1 = sempre no máximo",
    ),
    "Rough time, in seconds, for an axis to go from calm to full and back": (
        "軸が静かな状態から最大になり、また戻るまでのおおよその時間 (秒)",
        "축이 잔잔한 상태에서 최대가 되었다가 돌아오기까지의 대략적인 시간 (초)",
        "Tempo aproximado, em segundos, para um eixo ir do calmo ao máximo e voltar",
    ),

    # --- Music sync ---------------------------------------------------------
    "React to the kick drum of a MIDI file: a small punch on every hit and, optionally, a focus pulse": (
        "MIDI ファイルのキックドラムに反応し、キックごとに小さなパンチを加えます。オプションでフォーカスのパルスも加えられます",
        "MIDI 파일의 킥 드럼에 반응해 칠 때마다 작은 펀치를 주고, 선택적으로 초점 펄스도 줍니다",
        "Reage ao bumbo de um arquivo MIDI: um pequeno impacto a cada batida e, se quiser, um pulso de foco",
    ),
    "MIDI File": ("MIDI ファイル", "MIDI 파일", "Arquivo MIDI"),
    "A .mid file with the drum part. Kick notes are 35 and 36 (General MIDI), on any channel": (
        "ドラムパートを含む .mid ファイル。キックのノートは 35 と 36 (General MIDI) で、チャンネルは問いません",
        "드럼 파트가 담긴 .mid 파일. 킥 노트는 35와 36(General MIDI)이며 채널은 상관없습니다",
        "Um arquivo .mid com a parte de bateria. As notas de bumbo são 35 e 36 (General MIDI), em qualquer canal",
    ),
    "MIDI Starts at Frame": ("MIDI の開始フレーム", "MIDI 시작 프레임", "MIDI Começa no Quadro"),
    "Frame where the beginning of the MIDI file plays. Use the frame where the song starts in your timeline (new Blender scenes start at frame 1)": (
        "MIDI ファイルの先頭が再生されるフレーム。タイムライン上で曲が始まるフレームを指定してください (Blender の新しいシーンはフレーム 1 から始まります)",
        "MIDI 파일의 시작 부분이 재생되는 프레임. 타임라인에서 곡이 시작되는 프레임을 지정하세요 (Blender의 새 씬은 프레임 1에서 시작합니다)",
        "Quadro em que o início do arquivo MIDI toca. Use o quadro onde a música começa na sua linha do tempo (cenas novas do Blender começam no quadro 1)",
    ),
    "Kick Punch (mm)": ("キックのパンチ (mm)", "킥 펀치 (mm)", "Impacto do Bumbo (mm)"),
    "How far each kick pushes the camera towards what it sees, in millimetres": (
        "キックごとにカメラが被写体の方へ押し出される距離 (ミリメートル)",
        "킥마다 카메라가 피사체 쪽으로 밀리는 거리 (밀리미터)",
        "Quanto cada batida de bumbo empurra a câmera na direção do que ela vê, em milímetros",
    ),
    "Punch Release (ms)": ("パンチの戻り (ms)", "펀치 복귀 (ms)", "Retorno do Impacto (ms)"),
    "How long each punch takes to settle, in milliseconds": (
        "パンチが収まるまでの時間 (ミリ秒)",
        "펀치가 가라앉기까지 걸리는 시간 (밀리초)",
        "Quanto tempo cada impacto leva para voltar ao repouso, em milissegundos",
    ),
    "Aperture Pulse (f-stops)": ("絞りのパルス (F値)", "조리개 펄스 (F값)", "Pulso de Abertura (f-stops)"),
    "How far the f-stop drops on each kick (lower f-stop = more blur). Needs Depth of Field on the camera": (
        "キックごとに F値が下がる量 (F値が低いほどボケが強くなります)。カメラの被写界深度がオンである必要があります",
        "킥마다 F값이 내려가는 정도 (F값이 낮을수록 더 흐려집니다). 카메라의 피사계 심도가 켜져 있어야 합니다",
        "Quanto o f-stop cai a cada batida (f-stop menor = mais desfoque). Requer a profundidade de campo ligada na câmera",
    ),
    "Focus Pulse (m)": ("フォーカスのパルス (m)", "초점 펄스 (m)", "Pulso de Foco (m)"),
    "How far the focus shifts on each kick, in metres. Needs Depth of Field on the camera": (
        "キックごとに撮影距離が変化する量 (メートル)。カメラの被写界深度がオンである必要があります",
        "킥마다 초점이 이동하는 거리 (미터). 카메라의 피사계 심도가 켜져 있어야 합니다",
        "Quanto o foco se desloca a cada batida, em metros. Requer a profundidade de campo ligada na câmera",
    ),
    "Reacts to kick drum notes 35 and 36": (
        "キックドラムのノート 35 と 36 に反応します",
        "킥 드럼 노트 35와 36에 반응합니다",
        "Reage às notas de bumbo 35 e 36",
    ),

    # --- Advanced -----------------------------------------------------------
    "Seed": ("シード", "씨드", "Semente"),
    "Change it to get a different take with the same settings. The same seed and settings always give the same motion": (
        "同じ設定で別のテイクを得るには値を変えます。シードと設定が同じなら、常に同じ動きになります",
        "같은 설정으로 다른 테이크를 얻으려면 값을 바꾸세요. 씨드와 설정이 같으면 항상 같은 움직임이 나옵니다",
        "Mude para obter outra tomada com os mesmos ajustes. A mesma semente e os mesmos ajustes sempre geram o mesmo movimento",
    ),
    "Keyframe Step": ("キーフレーム間隔", "키 프레임 간격", "Intervalo entre Quadros-chave"),
    "Insert a keyframe every N frames. Keep 1 when Hand Tremor is on; higher values make lighter files but smooth out the fast shake": (
        "N フレームごとにキーフレームを挿入します。手ぶれがオンのときは 1 のままにしてください。大きい値ほどファイルは軽くなりますが、速い揺れがなめらかになって失われます",
        "N 프레임마다 키 프레임을 삽입합니다. 손떨림이 켜져 있으면 1로 두세요. 값이 클수록 파일은 가벼워지지만 빠른 떨림이 뭉개집니다",
        "Insere um quadro-chave a cada N quadros. Mantenha 1 quando o Tremor das Mãos estiver ligado; valores maiores deixam o arquivo mais leve, mas suavizam o tremor rápido",
    ),

    # --- Presets ------------------------------------------------------------
    "Preset": ("プリセット", "프리셋", "Predefinição"),
    "Saved settings. Pick one and press Apply": (
        "保存した設定。選んで「適用」を押してください",
        "저장된 설정. 하나를 고르고 '적용'을 누르세요",
        "Ajustes salvos. Escolha um e clique em Aplicar",
    ),
    "No presets yet": ("プリセットはまだありません", "아직 프리셋이 없습니다", "Nenhuma predefinição ainda"),
    "Apply": ("適用", "적용", "Aplicar"),
    "Apply Preset": ("プリセットを適用", "프리셋 적용", "Aplicar Predefinição"),
    "Load the selected preset into the settings below": (
        "選択したプリセットを下の設定に読み込みます",
        "선택한 프리셋을 아래 설정에 불러옵니다",
        "Carrega a predefinição selecionada nos ajustes abaixo",
    ),
    "Save Preset": ("プリセットを保存", "프리셋 저장", "Salvar Predefinição"),
    "Save the current settings as a preset you can use in any project": (
        "現在の設定を、どのプロジェクトでも使えるプリセットとして保存します",
        "현재 설정을 어느 프로젝트에서나 쓸 수 있는 프리셋으로 저장합니다",
        "Salva os ajustes atuais como uma predefinição que você pode usar em qualquer projeto",
    ),
    "Name": ("名前", "이름", "Nome"),
    "Preset name: letters, numbers, spaces, _ - and ( )": (
        "プリセット名: 文字、数字、スペース、_ - ( ) が使えます",
        "프리셋 이름: 글자, 숫자, 공백, _ - ( ) 사용 가능",
        "Nome da predefinição: letras, números, espaços, _ - e ( )",
    ),
    "Use only letters, numbers, spaces, _ - and ( )": (
        "文字、数字、スペース、_ - ( ) のみ使用できます",
        "글자, 숫자, 공백, _ - ( )만 사용할 수 있습니다",
        "Use apenas letras, números, espaços, _ - e ( )",
    ),
    "Delete Preset": ("プリセットを削除", "프리셋 삭제", "Apagar Predefinição"),
    "Delete the selected preset file": (
        "選択したプリセットのファイルを削除します",
        "선택한 프리셋 파일을 삭제합니다",
        "Apaga o arquivo da predefinição selecionada",
    ),
    "Open Presets Folder": ("プリセットフォルダーを開く", "프리셋 폴더 열기", "Abrir Pasta de Predefinições"),
    "Open the folder with your preset files, to back them up or share them": (
        "プリセットファイルのフォルダーを開きます (バックアップや共有に)",
        "프리셋 파일이 있는 폴더를 엽니다 (백업하거나 공유할 때)",
        "Abre a pasta com seus arquivos de predefinição, para fazer backup ou compartilhar",
    ),

    # --- About ----------------------------------------------------------------
    "Created by {}": ("作成: {}", "제작: {}", "Criado por {}"),
    "Made for the Free Music Resources channel": (
        "Free Music Resources チャンネルのために作られました",
        "Free Music Resources 채널을 위해 만들었습니다",
        "Feito para o canal Free Music Resources",
    ),
    "Website": ("ウェブサイト", "웹사이트", "Site"),
    "Documentation": ("ドキュメント", "문서", "Documentação"),
    "Report a Problem": ("問題を報告", "문제 신고", "Relatar um Problema"),

    # --- Operator checks and reports ----------------------------------------
    "Choose a camera from this scene first": (
        "先にこのシーンのカメラを選んでください",
        "먼저 이 씬의 카메라를 선택하세요",
        "Primeiro escolha uma câmera desta cena",
    ),
    "Choose a camera first": ("先にカメラを選んでください", "먼저 카메라를 선택하세요", "Primeiro escolha uma câmera"),
    "This camera has no hand-held motion": (
        "このカメラには手持ちモーションがありません",
        "이 카메라에는 핸드헬드 모션이 없습니다",
        "Esta câmera não tem movimento de câmera na mão",
    ),
    "The end frame comes before the start frame": (
        "終了フレームが開始フレームより前になっています",
        "종료 프레임이 시작 프레임보다 앞에 있습니다",
        "O quadro final vem antes do quadro inicial",
    ),
    "This camera is linked from another file and can't be changed": (
        "このカメラは別のファイルからリンクされているため変更できません",
        "이 카메라는 다른 파일에서 링크되어 변경할 수 없습니다",
        "Esta câmera está vinculada de outro arquivo e não pode ser alterada",
    ),
    "Music Sync is on but no MIDI file is chosen, so it was skipped": (
        "音楽同期がオンですが MIDI ファイルが選ばれていないため、スキップしました",
        "음악 동기화가 켜져 있지만 MIDI 파일이 선택되지 않아 건너뛰었습니다",
        "A sincronia musical está ligada, mas nenhum arquivo MIDI foi escolhido, então ela foi ignorada",
    ),
    "Could not read the MIDI file: {}": (
        "MIDI ファイルを読み込めませんでした: {}",
        "MIDI 파일을 읽을 수 없습니다: {}",
        "Não foi possível ler o arquivo MIDI: {}",
    ),
    "No kick drum notes (35 or 36) were found in the MIDI file": (
        "MIDI ファイルにキックドラムのノート (35 または 36) が見つかりませんでした",
        "MIDI 파일에서 킥 드럼 노트(35 또는 36)를 찾지 못했습니다",
        "Nenhuma nota de bumbo (35 ou 36) foi encontrada no arquivo MIDI",
    ),
    "Depth of Field is off on this camera, so the aperture and focus pulses were skipped": (
        "このカメラの被写界深度がオフのため、絞りとフォーカスのパルスはスキップしました",
        "이 카메라의 피사계 심도가 꺼져 있어 조리개와 초점 펄스를 건너뛰었습니다",
        "A profundidade de campo está desligada nesta câmera, então os pulsos de abertura e de foco foram ignorados",
    ),
    "The camera's f-stop is already animated, so the aperture pulse was skipped": (
        "カメラの F値はすでにアニメーションされているため、絞りのパルスはスキップしました",
        "카메라의 F값에 이미 애니메이션이 있어 조리개 펄스를 건너뛰었습니다",
        "O f-stop da câmera já está animado, então o pulso de abertura foi ignorado",
    ),
    "The camera focuses on an object, so the focus pulse was skipped": (
        "カメラに焦点オブジェクトが設定されているため、フォーカスのパルスはスキップしました",
        "카메라가 오브젝트에 초점을 맞추고 있어 초점 펄스를 건너뛰었습니다",
        "A câmera foca em um objeto, então o pulso de foco foi ignorado",
    ),
    "The camera's focus distance is already animated, so the focus pulse was skipped": (
        "カメラの撮影距離はすでにアニメーションされているため、フォーカスのパルスはスキップしました",
        "카메라의 초점 거리에 이미 애니메이션이 있어 초점 펄스를 건너뛰었습니다",
        "A distância de foco da câmera já está animada, então o pulso de foco foi ignorado",
    ),
    "Hand-held motion added to frames {start}-{end}": (
        "フレーム {start}〜{end} に手持ちモーションを追加しました",
        "프레임 {start}~{end}에 핸드헬드 모션을 추가했습니다",
        "Movimento de câmera na mão adicionado aos quadros {start}-{end}",
    ),
    "(1 kick)": ("(キック 1 回)", "(킥 1회)", "(1 batida de bumbo)"),
    "({count} kicks)": ("(キック {count} 回)", "(킥 {count}회)", "({count} batidas de bumbo)"),
    "Hand-held motion removed. The camera is back to how it was": (
        "手持ちモーションを削除しました。カメラは元の状態に戻りました",
        "핸드헬드 모션을 제거했습니다. 카메라가 원래 상태로 돌아왔습니다",
        "Movimento de câmera na mão removido. A câmera voltou a ser como era",
    ),
    "This scene has no camera": (
        "このシーンにはカメラがありません",
        "이 씬에는 카메라가 없습니다",
        "Esta cena não tem câmera",
    ),
    "Invalid preset name: {}": ("無効なプリセット名: {}", "잘못된 프리셋 이름: {}", "Nome de predefinição inválido: {}"),
    "Preset saved: {}": ("プリセットを保存しました: {}", "프리셋을 저장했습니다: {}", "Predefinição salva: {}"),
    "Preset applied: {}": ("プリセットを適用しました: {}", "프리셋을 적용했습니다: {}", "Predefinição aplicada: {}"),
    "Preset deleted: {}": ("プリセットを削除しました: {}", "프리셋을 삭제했습니다: {}", "Predefinição apagada: {}"),
    "This preset file is damaged and can't be read: {}": (
        "このプリセットファイルは壊れているため読み込めません: {}",
        "이 프리셋 파일이 손상되어 읽을 수 없습니다: {}",
        "Este arquivo de predefinição está danificado e não pode ser lido: {}",
    ),
    "The camera's lens settings are linked from another file, so the aperture and focus pulses were skipped": (
        "カメラのレンズ設定は別のファイルからリンクされているため、絞りとフォーカスのパルスはスキップしました",
        "카메라의 렌즈 설정이 다른 파일에서 링크되어 있어 조리개와 초점 펄스를 건너뛰었습니다",
        "As configurações de lente da câmera vêm de outro arquivo vinculado, então os pulsos de abertura e foco foram ignorados",
    ),
    "Preset not found: {}": ("プリセットが見つかりません: {}", "프리셋을 찾을 수 없습니다: {}", "Predefinição não encontrada: {}"),
}


def build() -> dict[str, dict[tuple[str, str], str]]:
    """The dictionary ``bpy.app.translations.register`` expects."""
    out: dict[str, dict[tuple[str, str], str]] = {}
    for column, (lang, locales) in enumerate(LOCALES.items()):
        table = {
            (ctx, english): texts[column]
            for english, texts in MESSAGES.items()
            for ctx in ((CONTEXT,) if english in OWN_CONTEXT else _CONTEXTS)
        }
        for locale in locales:
            out[locale] = table
    return out
