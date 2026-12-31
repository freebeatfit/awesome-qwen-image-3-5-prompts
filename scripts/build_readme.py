"""Render multilingual galleries and category pages from data/prompts.json."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "prompts.json"
PAGE_URL = "https://freebeat.ai/qwen-image-3-5-ai-image-generator"
REPO_URL = "https://github.com/freebeatfit/awesome-qwen-image-3-5-prompts"
SISTER_URL = "https://github.com/freebeatfit/awesome-gpt-image-2-prompts"
TITLE = "Awesome Qwen Image 3.5 Prompts"
CATEGORIES = [
    "posters-lettering", "album-covers", "product-ads", "portraits",
    "characters-illustration", "scenes", "spaces", "edit-one-thing",
    "change-the-words", "restyle-photo",
]
CATEGORY_NAMES = {
    "posters-lettering": "Posters & lettering",
    "album-covers": "Album covers & music",
    "product-ads": "Product & ads",
    "portraits": "Portraits",
    "characters-illustration": "Characters & illustration",
    "scenes": "Cinematic scenes",
    "spaces": "Interiors & places",
    "edit-one-thing": "Edit one thing",
    "change-the-words": "Change the words in a picture",
    "restyle-photo": "Restyle a photo",
}
LANGUAGES = {
    "en": {"name":"English", "open":"Open Freebeat's AI image generator →", "intro":"A practical Qwen Image 3.5 prompts library for Alibaba's Qwen image model. Browse the qwen-image-3.5 collection for posters, album covers, products, portraits, characters, cinematic scenes, spaces and focused edits.", "facts":"Qwen Image 3.5 is an image model by Alibaba's Qwen team. It makes images from text and edits images.", "count":"{n} prompts to copy, in 10 categories", "how":"How to use this library", "how_text":"Choose a prompt, copy it, then adapt the subject, words and visual direction to your own brief.", "categories":"Categories", "prompt":"Prompt", "source":"Source", "original":"Freebeat original", "sister":"See the GPT Image 2 prompt library", "text":"Text to image", "edit":"Edit an image", "skill":"Install as a skill", "skill_text":"Use these prompts in Claude Code or Codex.", "add":"Add a prompt", "issue":"Submit an issue", "pull":"Open a pull request", "star":"Star this repo to find it again.", "preview":"Preview made with"},
    "pt": {"name":"Português", "open":"Abrir o gerador de imagens com IA da Freebeat →", "intro":"Uma biblioteca prática de prompts para Qwen Image 3.5, o modelo de imagens da equipe Qwen da Alibaba. Encontre ideias para cartazes, capas, produtos, retratos, personagens, cenas, espaços e edições precisas.", "facts":"Qwen Image 3.5 é um modelo de imagens da equipe Qwen da Alibaba. Ele cria imagens a partir de texto e edita imagens.", "count":"{n} prompts para copiar, em 10 categorias", "how":"Como usar esta biblioteca", "how_text":"Escolha um prompt, copie-o e adapte o tema, as palavras e a direção visual ao seu briefing.", "categories":"Categorias", "prompt":"Prompt", "source":"Fonte", "original":"Original da Freebeat", "sister":"Ver a biblioteca de prompts do GPT Image 2", "text":"Texto para imagem", "edit":"Editar uma imagem", "skill":"Instale como skill", "skill_text":"Use estes prompts no Claude Code ou no Codex.", "add":"Adicione um prompt", "issue":"Abra uma issue", "pull":"Abra um pull request", "star":"Dê uma estrela ao repositório para encontrá-lo de novo.", "preview":"Prévia feita com"},
    "es": {"name":"Español", "open":"Abrir el generador de imágenes con IA de Freebeat →", "intro":"Una biblioteca práctica de prompts para Qwen Image 3.5, el modelo de imágenes del equipo Qwen de Alibaba. Incluye carteles, portadas, productos, retratos, personajes, escenas, espacios y ediciones precisas.", "facts":"Qwen Image 3.5 es un modelo de imágenes del equipo Qwen de Alibaba. Crea imágenes a partir de texto y edita imágenes.", "count":"{n} prompts para copiar, en 10 categorías", "how":"Cómo usar esta biblioteca", "how_text":"Elige un prompt, cópialo y adapta el tema, las palabras y la dirección visual a tu encargo.", "categories":"Categorías", "prompt":"Prompt", "source":"Fuente", "original":"Original de Freebeat", "sister":"Ver la biblioteca de prompts de GPT Image 2", "text":"Texto a imagen", "edit":"Editar una imagen", "skill":"Instala la skill", "skill_text":"Usa estos prompts en Claude Code o Codex.", "add":"Añade un prompt", "issue":"Abre una issue", "pull":"Abre un pull request", "star":"Dale una estrella al repositorio para volver a encontrarlo.", "preview":"Vista previa hecha con"},
    "ja": {"name":"日本語", "open":"FreebeatのAI画像ジェネレーターを開く →", "intro":"AlibabaのQwenチームによる画像モデル、Qwen Image 3.5の実用的なプロンプト集です。ポスター、アルバムカバー、商品、ポートレート、キャラクター、シーン、空間、画像編集を収録しています。", "facts":"Qwen Image 3.5はAlibabaのQwenチームによる画像モデルです。テキストから画像を作成し、画像を編集できます。", "count":"コピーして使えるプロンプト {n} 件、10カテゴリー", "how":"このライブラリの使い方", "how_text":"プロンプトを選んでコピーし、題材や文字、ビジュアルの方向性を自分の依頼に合わせて調整してください。", "categories":"カテゴリー", "prompt":"プロンプト", "source":"出典", "original":"Freebeat オリジナル", "sister":"GPT Image 2のプロンプトライブラリを見る", "text":"テキストから画像", "edit":"画像を編集", "skill":"スキルとしてインストール", "skill_text":"Claude CodeやCodexでプロンプトを活用できます。", "add":"プロンプトを追加", "issue":"Issueを作成", "pull":"プルリクエストを作成", "star":"また見つけられるように、このリポジトリにスターを付けてください。", "preview":"プレビュー作成モデル"},
    "ko": {"name":"한국어", "open":"Freebeat AI 이미지 생성기 열기 →", "intro":"Alibaba Qwen 팀의 이미지 모델 Qwen Image 3.5를 위한 실용적인 프롬프트 모음입니다. 포스터, 앨범 커버, 제품, 인물, 캐릭터, 장면, 공간과 정밀한 편집을 다룹니다.", "facts":"Qwen Image 3.5는 Alibaba Qwen 팀의 이미지 모델입니다. 텍스트로 이미지를 만들고 이미지를 편집합니다.", "count":"복사해서 쓰는 프롬프트 {n}개, 10개 카테고리", "how":"이 라이브러리 사용법", "how_text":"프롬프트를 골라 복사한 뒤 주제, 문구와 시각적 방향을 자신의 요청에 맞게 조정하세요.", "categories":"카테고리", "prompt":"프롬프트", "source":"출처", "original":"Freebeat 오리지널", "sister":"GPT Image 2 프롬프트 라이브러리 보기", "text":"텍스트로 이미지 만들기", "edit":"이미지 편집", "skill":"스킬 설치", "skill_text":"Claude Code나 Codex에서 이 프롬프트를 사용하세요.", "add":"프롬프트 추가", "issue":"이슈 등록", "pull":"풀 리퀘스트 열기", "star":"다시 찾을 수 있도록 저장소에 별을 남겨 주세요.", "preview":"미리보기 제작 모델"},
    "de": {"name":"Deutsch", "open":"Freebeats KI-Bildgenerator öffnen →", "intro":"Eine praktische Prompt-Bibliothek für Qwen Image 3.5, das Bildmodell des Qwen-Teams von Alibaba. Mit Ideen für Plakate, Albumcover, Produkte, Porträts, Figuren, Szenen, Räume und gezielte Bildbearbeitung.", "facts":"Qwen Image 3.5 ist ein Bildmodell des Qwen-Teams von Alibaba. Es erstellt Bilder aus Text und bearbeitet Bilder.", "count":"{n} Prompts zum Kopieren in 10 Kategorien", "how":"So verwendest du diese Bibliothek", "how_text":"Wähle einen Prompt, kopiere ihn und passe Motiv, Wörter und visuelle Richtung an dein Briefing an.", "categories":"Kategorien", "prompt":"Prompt", "source":"Quelle", "original":"Freebeat-Original", "sister":"Zur GPT-Image-2-Prompt-Bibliothek", "text":"Text zu Bild", "edit":"Bild bearbeiten", "skill":"Als Skill installieren", "skill_text":"Nutze diese Prompts in Claude Code oder Codex.", "add":"Prompt hinzufügen", "issue":"Issue erstellen", "pull":"Pull Request öffnen", "star":"Gib dem Repository einen Stern, damit du es wiederfindest.", "preview":"Vorschau erstellt mit"},
    "fr": {"name":"Français", "open":"Ouvrir le générateur d'images IA de Freebeat →", "intro":"Une bibliothèque pratique de prompts pour Qwen Image 3.5, le modèle d’images de l’équipe Qwen d’Alibaba. Affiches, pochettes, produits, portraits, personnages, scènes, espaces et retouches précises.", "facts":"Qwen Image 3.5 est un modèle d’images de l’équipe Qwen d’Alibaba. Il crée des images à partir de texte et modifie des images.", "count":"{n} prompts à copier, en 10 catégories", "how":"Utiliser cette bibliothèque", "how_text":"Choisissez un prompt, copiez-le, puis adaptez le sujet, les mots et la direction visuelle à votre brief.", "categories":"Catégories", "prompt":"Prompt", "source":"Source", "original":"Original Freebeat", "sister":"Voir la bibliothèque de prompts GPT Image 2", "text":"Texte vers image", "edit":"Modifier une image", "skill":"Installer comme skill", "skill_text":"Utilisez ces prompts dans Claude Code ou Codex.", "add":"Ajouter un prompt", "issue":"Ouvrir une issue", "pull":"Ouvrir une pull request", "star":"Ajoutez une étoile au dépôt pour le retrouver.", "preview":"Aperçu réalisé avec"},
    "hi": {"name":"हिन्दी", "open":"Freebeat का AI इमेज जनरेटर खोलें →", "intro":"Alibaba की Qwen टीम के इमेज मॉडल Qwen Image 3.5 के लिए व्यावहारिक प्रॉम्प्ट लाइब्रेरी। पोस्टर, एल्बम कवर, उत्पाद, पोर्ट्रेट, किरदार, दृश्य, जगहें और सटीक एडिट के उदाहरण पाएँ।", "facts":"Qwen Image 3.5 Alibaba की Qwen टीम का इमेज मॉडल है। यह टेक्स्ट से इमेज बनाता है और इमेज एडिट करता है।", "count":"कॉपी करने के लिए {n} प्रॉम्प्ट, 10 श्रेणियों में", "how":"इस लाइब्रेरी का उपयोग", "how_text":"प्रॉम्प्ट चुनें, कॉपी करें और अपने ब्रीफ़ के अनुसार विषय, शब्द और दृश्य दिशा बदलें।", "categories":"श्रेणियाँ", "prompt":"प्रॉम्प्ट", "source":"स्रोत", "original":"Freebeat मूल", "sister":"GPT Image 2 प्रॉम्प्ट लाइब्रेरी देखें", "text":"टेक्स्ट से इमेज", "edit":"इमेज एडिट करें", "skill":"स्किल के रूप में इंस्टॉल करें", "skill_text":"Claude Code या Codex में इन प्रॉम्प्ट्स का उपयोग करें।", "add":"प्रॉम्प्ट जोड़ें", "issue":"Issue सबमिट करें", "pull":"Pull Request खोलें", "star":"इसे दोबारा आसानी से खोजने के लिए रिपॉजिटरी को Star करें।", "preview":"प्रीव्यू इससे बनाया गया"},
    "zh-CN": {"name":"简体中文", "open":"打开 Freebeat 的 AI 图片生成器 →", "intro":"这是 Alibaba Qwen 团队图像模型 Qwen Image 3.5 的实用提示词库。按海报、专辑封面、产品、肖像、角色、电影感场景、空间和图片编辑整理。", "facts":"Qwen Image 3.5 是 Alibaba Qwen 团队的图像模型。它能根据文字生成图片，也能编辑图片。", "count":"{n} 条可直接复制的提示词，分 10 类", "how":"如何使用这个库", "how_text":"挑一条，复制，再按你的需求改主题、文字和视觉方向。", "categories":"分类", "prompt":"提示词", "source":"来源", "original":"Freebeat 原创", "sister":"查看 GPT Image 2 提示词库", "text":"文生图", "edit":"编辑图片", "skill":"安装为技能", "skill_text":"在 Claude Code 或 Codex 中使用这些提示词。", "add":"提交提示词", "issue":"提交 Issue", "pull":"发起 Pull Request", "star":"给仓库点个 Star，下次直接找到。", "preview":"预览由以下模型制作"},
}
CATEGORY_TRANSLATIONS = {
    "pt":{"posters-lettering":"Cartazes e letras","album-covers":"Capas de álbuns e música","product-ads":"Produtos e anúncios","portraits":"Retratos","characters-illustration":"Personagens e ilustração","scenes":"Cenas cinematográficas","spaces":"Interiores e lugares","edit-one-thing":"Editar uma coisa","change-the-words":"Mudar as palavras numa imagem","restyle-photo":"Mudar o estilo de uma foto"},
    "es":{"posters-lettering":"Carteles y letras","album-covers":"Portadas y música","product-ads":"Productos y anuncios","portraits":"Retratos","characters-illustration":"Personajes e ilustración","scenes":"Escenas cinematográficas","spaces":"Interiores y lugares","edit-one-thing":"Editar una cosa","change-the-words":"Cambiar las palabras de una imagen","restyle-photo":"Cambiar el estilo de una foto"},
    "ja":{"posters-lettering":"ポスターとレタリング","album-covers":"アルバムカバーと音楽","product-ads":"商品と広告","portraits":"ポートレート","characters-illustration":"キャラクターとイラスト","scenes":"シネマティックなシーン","spaces":"インテリアと場所","edit-one-thing":"一箇所を編集","change-the-words":"画像内の文字を変更","restyle-photo":"写真のスタイルを変更"},
    "ko":{"posters-lettering":"포스터와 레터링","album-covers":"앨범 커버와 음악","product-ads":"제품과 광고","portraits":"인물 사진","characters-illustration":"캐릭터와 일러스트","scenes":"영화 같은 장면","spaces":"실내와 장소","edit-one-thing":"한 가지 편집","change-the-words":"그림 속 문구 바꾸기","restyle-photo":"사진 스타일 바꾸기"},
    "de":{"posters-lettering":"Plakate & Schrift","album-covers":"Albumcover & Musik","product-ads":"Produkte & Werbung","portraits":"Porträts","characters-illustration":"Figuren & Illustration","scenes":"Cinematische Szenen","spaces":"Innenräume & Orte","edit-one-thing":"Eine Sache bearbeiten","change-the-words":"Wörter in einem Bild ändern","restyle-photo":"Foto neu gestalten"},
    "fr":{"posters-lettering":"Affiches et lettrage","album-covers":"Pochettes et musique","product-ads":"Produits et publicité","portraits":"Portraits","characters-illustration":"Personnages et illustration","scenes":"Scènes cinématographiques","spaces":"Intérieurs et lieux","edit-one-thing":"Modifier une chose","change-the-words":"Changer les mots d’une image","restyle-photo":"Changer le style d’une photo"},
    "hi":{"posters-lettering":"पोस्टर और लेटरिंग","album-covers":"एल्बम कवर और संगीत","product-ads":"उत्पाद और विज्ञापन","portraits":"पोर्ट्रेट","characters-illustration":"किरदार और इलस्ट्रेशन","scenes":"सिनेमाई दृश्य","spaces":"इंटीरियर और जगहें","edit-one-thing":"एक चीज़ एडिट करें","change-the-words":"तस्वीर के शब्द बदलें","restyle-photo":"फोटो की शैली बदलें"},
    "zh-CN":{"posters-lettering":"海报与文字设计","album-covers":"专辑封面与音乐","product-ads":"产品与广告","portraits":"肖像","characters-illustration":"角色与插画","scenes":"电影感场景","spaces":"室内与地点","edit-one-thing":"只改一处","change-the-words":"改图片里的文字","restyle-photo":"重塑照片风格"},
}


def validate_entries(entries):
    if not isinstance(entries, list):
        raise ValueError("prompts.json must contain a list")
    required = {"id", "title", "model", "category", "mode", "aspect_ratio", "language", "prompt", "creator", "post_url", "date_added", "preview", "preview_model"}
    ids = set()
    for entry in entries:
        missing = required - entry.keys()
        if missing:
            raise ValueError(f"{entry.get('id', '<unknown>')} missing {sorted(missing)}")
        if entry["id"] in ids or entry["category"] not in CATEGORIES:
            raise ValueError(f"invalid or duplicate entry {entry['id']}")
        ids.add(entry["id"])
        expected_mode = "text" if CATEGORIES.index(entry["category"]) < 7 else "edit"
        if entry["mode"] != expected_mode or entry["model"] != "Qwen Image 3.5" or not re.fullmatch(r"\d+:\d+", entry["aspect_ratio"]):
            raise ValueError(f"invalid model, mode, or aspect ratio for {entry['id']}")
        if entry["creator"] == "Freebeat original":
            if entry["post_url"]:
                raise ValueError(f"original entry has post_url: {entry['id']}")
        elif not entry["post_url"].startswith("https://"):
            raise ValueError(f"published entry needs post_url: {entry['id']}")
        if bool(entry["preview"]) != bool(entry["preview_model"]):
            raise ValueError(f"preview and preview_model must be set together: {entry['id']}")
        if entry["preview"] and not entry["preview"].startswith("previews/"):
            raise ValueError(f"preview must live under previews/: {entry['id']}")
        if entry["preview"] and not (ROOT / entry["preview"]).is_file():
            raise ValueError(f"preview file is missing: {entry['id']}")


def load_entries():
    entries = json.loads(DATA_PATH.read_text())
    validate_entries(entries)
    return entries


def freebeat_url(prompt_id=None):
    query = "utm_source=github&utm_medium=awesome&utm_campaign=qwen-image-3-5"
    if prompt_id is not None:
        query = f"prompt_id={quote(prompt_id)}&{query}"
    return f"{PAGE_URL}?{query}"


def readme_path(language):
    return ROOT / ("README.md" if language == "en" else f"README.{language}.md")


def category_name(category, language):
    return CATEGORY_TRANSLATIONS.get(language, {}).get(category, CATEGORY_NAMES[category])


def switcher(language):
    return " | ".join(f"**{labels['name']}**" if code == language else f"[{labels['name']}]({readme_path(code).name})" for code, labels in LANGUAGES.items())


def credit(entry, labels):
    if entry["creator"] == "Freebeat original":
        return labels["original"]
    return f"[{entry['creator']}]({entry['post_url']})"


def preview_block(entries, labels):
    by_category = [[entry for entry in in_category(entries, category) if entry["preview"]] for category in CATEGORIES]
    featured = [group[0] for group in by_category if group][:6]
    if not featured:
        return []
    lines = ["<table>", "<tr>"]
    for index, entry in enumerate(featured):
        if index and index % 3 == 0:
            lines += ["</tr>", "<tr>"]
        link = freebeat_url(entry["id"])
        lines.append(f'<td><a href="{link}"><img src="{entry["preview"]}" width="320" alt="{entry["title"]}"></a></td>')
    lines += ["</tr>", "</table>", "", f"*{labels['preview']} {featured[0]['preview_model']}*", ""]
    return lines


def card(entry, labels, root=""):
    link = freebeat_url(entry["id"])
    kind = labels["text"] if entry["mode"] == "text" else labels["edit"]
    lines = [f'<a id="{entry["id"]}"></a>', f"### {entry['title']}", "", f"{kind} · {entry['aspect_ratio']} · {credit(entry, labels)}", "", f"**[{labels['open']}]({link})**", ""]
    if entry["preview"]:
        lines += [f'<a href="{link}"><img src="{root}{entry["preview"]}" width="320" alt="{entry["title"]}"></a>', "", f"*{labels['preview']} {entry['preview_model']}*", ""]
    lines += ["<details>", f"<summary>{labels['prompt']}</summary>", "", f"```text\n{entry['prompt']}\n```", "", "</details>", ""]
    return lines


def in_category(entries, category):
    return [entry for entry in entries if entry["category"] == category]


def render_readme(language, entries):
    labels = LANGUAGES[language]
    lines = [switcher(language), "", f"# {TITLE}", "", f"> **[{labels['sister']}]({SISTER_URL})**", "", labels["intro"], "", f"**{labels['count'].format(n=len(entries))}**", "", f"**[{labels['open']}]({freebeat_url()})**", "", labels["facts"], ""]
    lines += preview_block(entries, labels)
    lines += [f"## {labels['how']}", "", labels["how_text"], "", f"## {labels['categories']}", ""]
    lines += [f"- [{category_name(category, language)}](#{category}) ({len(in_category(entries, category))})" for category in CATEGORIES] + [""]
    for category in CATEGORIES:
        lines += [f'<a id="{category}"></a>', f"## {category_name(category, language)}", ""]
        for entry in in_category(entries, category):
            lines += card(entry, labels)
    lines += [f"## {labels['skill']}", "", f"{labels['skill_text']} [SKILL.md](SKILL.md)", "", f"## {labels['add']}", "", f"[{labels['issue']}]({REPO_URL}/issues/new?template=add-a-prompt.yml) · [{labels['pull']}]({REPO_URL}/compare)", "", f"★ **{labels['star']}**", "", "[MIT](LICENSE)"]
    return "\n".join(lines) + "\n"


def render_category(category, entries):
    lines = [f"# Qwen Image 3.5 prompts: {CATEGORY_NAMES[category]}", "", f"[← {TITLE}](../README.md)", ""]
    for entry in in_category(entries, category):
        lines += card(entry, LANGUAGES["en"], root="../")
    return "\n".join(lines).rstrip() + "\n"


def prompt_files(entries, check=False):
    directory = ROOT / "data" / "prompts"
    expected = {entry["id"] for entry in entries}
    stale = [path for path in directory.glob("*.txt") if path.stem not in expected]
    if check:
        errors = [str(path.relative_to(ROOT)) for path in stale]
        for entry in entries:
            path = directory / f"{entry['id']}.txt"
            if not path.exists() or path.read_text() != entry["prompt"] + "\n":
                errors.append(str(path.relative_to(ROOT)))
        return errors
    for path in stale:
        path.unlink()
    for entry in entries:
        (directory / f"{entry['id']}.txt").write_text(entry["prompt"] + "\n")
    return []


def render_all(entries):
    pages = {readme_path(language): render_readme(language, entries) for language in LANGUAGES}
    pages.update({ROOT / "prompts" / f"{category}.md": render_category(category, entries) for category in CATEGORIES})
    return pages


def main():
    check = "--check" in sys.argv
    entries = load_entries()
    pages = render_all(entries)
    if check:
        errors = []
        for path, content in pages.items():
            if not path.exists() or path.read_text() != content:
                errors.append(str(path.relative_to(ROOT)))
        errors += prompt_files(entries, check=True)
        if errors:
            print("out of date: " + ", ".join(errors))
            return 1
        print(f"build_readme --check passed ({len(pages)} generated files and {len(entries)} prompt files current)")
        return 0
    prompt_files(entries)
    for path, content in pages.items():
        path.write_text(content)
    print(f"generated {len(pages)} pages and {len(entries)} prompt files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
