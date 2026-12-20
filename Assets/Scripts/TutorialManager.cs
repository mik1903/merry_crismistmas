using UnityEngine;
using UnityEngine.UI;

public class TutorialManager : MonoBehaviour
{
    public static TutorialManager Instance { get; private set; }
    public const string CompletionKey = "SantaTutorial2026Complete";

    [SerializeField] private GameObject joystickTutorialPanel;
    [SerializeField] private GameObject dropTutorialPanel;

    private static readonly Color Ink = new Color32(20, 42, 48, 255);
    private static readonly Color Cream = new Color32(255, 245, 224, 255);
    private static readonly Color Gold = new Color32(255, 202, 119, 255);
    private static readonly Color Quiet = new Color32(207, 225, 215, 255);
    private static readonly Color Inactive = new Color32(46, 77, 81, 255);

    private static readonly string[] StepNames = { "MOVE", "AIM", "DROP" };
    private static readonly string[] Headlines = { "Steer Santa", "Line up the gift", "Drop into the chimney" };
    private static readonly string[] Descriptions =
    {
        "Santa flies forward on his own. Move the left joystick up or down to change height.",
        "Watch the next chimney. Line up the back of the sleigh with the opening so the gift can fall straight in.",
        "Tap the right half of the screen to let go. Gifts vary in size, so aim for the center of the opening."
    };
    private static readonly string[] Hints =
    {
        "Keyboard: Up and Down",
        "The higher you fly, the longer a gift takes to fall.",
        "Keyboard: Space   |   A delivery earns one point."
    };

    private Font font;
    private RectTransform safeFrame;
    private GameObject overlay;
    private Text headline, instruction, hint, nextLabel, progress;
    private readonly Image[] stepBars = new Image[3];
    private readonly Text[] stepLabels = new Text[3];
    private Rect previousSafeArea;
    private int screenWidth, screenHeight;
    private int step;
    private int closedFrame = -10;
    private float previousTimeScale = 1f;
    public bool IsShowing { get; private set; }
    public bool BlocksGameplayInput => IsShowing || Time.frameCount <= closedFrame + 1;

    private void Awake()
    {
        if (Instance != null && Instance != this)
        {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        if (joystickTutorialPanel != null) joystickTutorialPanel.SetActive(false);
        if (dropTutorialPanel != null) dropTutorialPanel.SetActive(false);
    }

    public void StartTutorial()
    {
        if (IsShowing) return;
        if (overlay == null) BuildOverlay();

        previousTimeScale = Time.timeScale;
        IsShowing = true;
        Time.timeScale = 0f;
        step = 0;
        overlay.SetActive(true);
        UpdateSafeArea();
        RefreshStep();
    }

    private void Update()
    {
        if (!IsShowing) return;
        UpdateSafeArea();
        if (Input.GetKeyDown(KeyCode.Escape))
            EndTutorial(true);
        else if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter))
            NextStep();
        else if (Input.GetKeyDown(KeyCode.LeftArrow))
            Back();
    }

    private void NextStep()
    {
        if (!IsShowing) return;
        if (step == StepNames.Length - 1)
            EndTutorial(true);
        else
        {
            step++;
            RefreshStep();
        }
    }

    private void Back()
    {
        if (!IsShowing || step == 0) return;
        step--;
        RefreshStep();
    }

    private void EndTutorial(bool remember)
    {
        if (!IsShowing) return;
        closedFrame = Time.frameCount;
        IsShowing = false;
        if (overlay != null) overlay.SetActive(false);
        Time.timeScale = previousTimeScale;
        if (!remember) return;
        PlayerPrefs.SetInt(CompletionKey, 1);
        // The original spawner uses this flag to stop forcing tutorial obstacles.
        PlayerPrefs.SetInt("TutorialComplete", 1);
        PlayerPrefs.Save();
    }

    private void OnDisable() => EndTutorial(false);

    private void OnDestroy()
    {
        if (Instance == this) Instance = null;
    }

    private void RefreshStep()
    {
        headline.text = Headlines[step];
        instruction.text = Descriptions[step];
        hint.text = Hints[step];
        nextLabel.text = step == 2 ? "Start flying" : "Next";
        progress.text = $"HOW TO PLAY  /  {step + 1} OF 3";
        backButton.gameObject.SetActive(step > 0);
        for (int i = 0; i < stepBars.Length; i++)
        {
            stepBars[i].color = i == step ? Gold : Inactive;
            stepLabels[i].color = i == step ? Ink : Quiet;
        }
    }

    private Button backButton;

    private void BuildOverlay()
    {
        font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        overlay = new GameObject("Santa How to Play", typeof(RectTransform), typeof(Canvas),
                                 typeof(CanvasScaler), typeof(GraphicRaycaster));
        overlay.transform.SetParent(transform, false);
        Canvas canvas = overlay.GetComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 25000;

        CanvasScaler scaler = overlay.GetComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1280, 720);
        scaler.matchWidthOrHeight = 0.5f;

        RectTransform root = overlay.GetComponent<RectTransform>();
        RectTransform scrim = Fill("Scrim", root, 0, 0, 1, 1, new Color32(9, 22, 29, 210), true);
        safeFrame = Region("Safe area", scrim, 0, 0, 1, 1);
        RectTransform card = Fill("Tutorial card", safeFrame, .16f, .08f, .84f, .92f, Ink);
        Fill("Gold detail", card, 0, .985f, 1, 1, Gold);

        progress = Label("How to play", card, .07f, .855f, .92f, .95f, "", 25, Gold, TextAnchor.MiddleLeft);
        for (int i = 0; i < StepNames.Length; i++)
        {
            float left = .07f + i * .29f;
            var tab = Fill(StepNames[i], card, left, .72f, left + .275f, .835f, Inactive);
            stepBars[i] = tab.GetComponent<Image>();
            stepLabels[i] = Label("Step label", tab, .02f, 0, .98f, 1, StepNames[i], 25, Quiet, TextAnchor.MiddleCenter);
            stepLabels[i].fontStyle = FontStyle.Bold;
        }

        headline = Label("Headline", card, .07f, .555f, .94f, .69f, "", 56, Cream, TextAnchor.MiddleLeft);
        headline.fontStyle = FontStyle.Bold;
        instruction = Label("Instruction", card, .07f, .33f, .93f, .55f, "", 36, Cream, TextAnchor.MiddleLeft);
        hint = Label("Hint", card, .07f, .228f, .93f, .335f, "", 27, Quiet, TextAnchor.MiddleLeft);

        MakeButton("Skip tutorial", card, .07f, .06f, .31f, .195f, Inactive, Cream,
                   () => EndTutorial(true), out _);
        backButton = MakeButton("Back", card, .45f, .06f, .64f, .195f, Inactive, Cream, Back, out _);
        MakeButton("Next", card, .665f, .06f, .93f, .195f, Gold, Ink, NextStep, out nextLabel);
        overlay.SetActive(false);
    }

    private void UpdateSafeArea()
    {
        Rect area = Screen.safeArea;
        if (area == previousSafeArea && Screen.width == screenWidth && Screen.height == screenHeight) return;
        screenWidth = Screen.width;
        screenHeight = Screen.height;
        previousSafeArea = area;
        if (screenWidth <= 0 || screenHeight <= 0) return;

        safeFrame.anchorMin = new Vector2(area.xMin / screenWidth, area.yMin / screenHeight);
        safeFrame.anchorMax = new Vector2(area.xMax / screenWidth, area.yMax / screenHeight);
    }

    private static RectTransform Region(string name, RectTransform parent, float l, float b, float r, float t)
    {
        var holder = new GameObject(name, typeof(RectTransform));
        holder.layer = 5;
        var rect = holder.GetComponent<RectTransform>();
        rect.SetParent(parent, false);
        rect.anchorMin = new Vector2(l, b);
        rect.anchorMax = new Vector2(r, t);
        rect.offsetMin = rect.offsetMax = Vector2.zero;
        return rect;
    }

    private static RectTransform Fill(string name, RectTransform parent, float l, float b, float r, float t,
                                      Color color, bool raycast = false)
    {
        RectTransform rect = Region(name, parent, l, b, r, t);
        Image image = rect.gameObject.AddComponent<Image>();
        image.color = color;
        image.raycastTarget = raycast;
        return rect;
    }

    private Text Label(string name, RectTransform parent, float l, float b, float r, float t,
                       string text, int size, Color color, TextAnchor alignment)
    {
        Text label = Region(name, parent, l, b, r, t).gameObject.AddComponent<Text>();
        label.font = font;
        label.fontSize = size;
        label.resizeTextForBestFit = true;
        label.resizeTextMinSize = 14;
        label.resizeTextMaxSize = size;
        label.horizontalOverflow = HorizontalWrapMode.Wrap;
        label.verticalOverflow = VerticalWrapMode.Truncate;
        label.alignment = alignment;
        label.color = color;
        label.text = text;
        label.raycastTarget = false;
        return label;
    }

    private Button MakeButton(string title, RectTransform parent, float l, float b, float r, float t,
                              Color surface, Color color, UnityEngine.Events.UnityAction callback, out Text label)
    {
        RectTransform rect = Fill(title, parent, l, b, r, t, surface, true);
        Button button = rect.gameObject.AddComponent<Button>();
        button.targetGraphic = rect.GetComponent<Image>();
        button.navigation = new Navigation { mode = Navigation.Mode.None };
        button.onClick.AddListener(callback);
        label = Label(title, rect, .06f, 0, .94f, 1, title, 30, color, TextAnchor.MiddleCenter);
        label.fontStyle = FontStyle.Bold;
        return button;
    }
}
