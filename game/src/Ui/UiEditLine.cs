using Godot;
using H5.Core.Ui;

namespace H5Reborn.Ui;

/// <summary>
/// WindowEditLine: single-line text input drawn with the original bitmap fonts
/// (style from the &lt;edit&gt; markup macro) and a blinking caret.
/// </summary>
public partial class UiEditLine : UiNode
{
    string _value = "";
    double _blink;
    public int MaxLength { get; set; } = 128;
    public bool Password { get; set; }
    public string Style { get; set; } = "<edit>";

    public event Action<string>? Submitted;
    public event Action<string>? Changed;

    /// <summary>
    /// Run the data's SequienceOnReturn / OnEscape / OnFocusLost commands through the screen's bus (opt-in: the other
    /// screens' edit lines are still driven by code through <see cref="Submitted"/>).
    /// </summary>
    public bool RunDataSequences { get; set; }

    void RunSequence(List<UiCommand> commands)
    {
        if (!RunDataSequences) return;
        foreach (var c in commands) (Screen?.Bus ?? UiMessageBus.Global).Dispatch(c, this);
    }

    int _caret;
    bool _selectAll;

    public string Value
    {
        get => _value;
        set { _value = value ?? ""; _caret = _value.Length; _selectAll = false; Changed?.Invoke(_value); QueueRedraw(); }
    }

    /// <summary>TextEntryType ETET_NUMERIC of the data window (e.g. the hire screen's count edit box).</summary>
    public bool Numeric => (string?)Window.RawInstance?.Element("TextEntryType") == "ETET_NUMERIC";

    public UiEditLine(UiWindow w) : base(w)
    {
        FocusMode = FocusModeEnum.All;
        MouseFilter = MouseFilterEnum.Stop;
        MouseDefaultCursorShape = CursorShape.Ibeam;
        SetProcess(true);
        if (H5.Core.Data.XmlHelpers.Int(Window.RawInstance, "MaxLength", 0) is > 0 and var max) MaxLength = max;
        FocusExited += () => RunSequence(w.OnFocusLost);
        FocusEntered += () => { _caret = _value.Length; _selectAll = _value.Length > 0; QueueRedraw(); };
    }

    public override void _Process(double delta)
    {
        _blink += delta;
        if (HasFocus()) QueueRedraw();
    }

    public override void _Draw()
    {
        base._Draw();
        var shown = Password ? new string('*', _value.Length) : _value;
        var layout = BitmapTextLayout.Build(Style + Escape(shown), null, new Rect2(0, 0, 100000, Size.Y), UiAlign.Center, wrap: false);
        if (HasFocus() && _selectAll && _value.Length > 0)
            DrawRect(new Rect2(0, 1, Math.Max(2, layout.Size.X), Math.Max(1, Size.Y - 2)), new Color(0.2f, 0.3f, 0.65f, 0.6f));
        layout.Draw(this);
        if (HasFocus() && !_selectAll && (int)(_blink * 2) % 2 == 0)
        {
            var prefix = BitmapTextLayout.Build(Style + Escape(shown[..Math.Clamp(_caret, 0, shown.Length)]), null,
                new Rect2(0, 0, 100000, Size.Y), UiAlign.Center, wrap: false);
            float x = prefix.Size.X + 1;
            DrawLine(new Vector2(x, 1), new Vector2(x, Math.Max(2, Size.Y - 1)), Colors.White, 1);
        }
    }

    // A literal '<' would start a tag in markup.
    static string Escape(string s) => s.Replace('<', '‹').Replace('>', '›');

    public override void _GuiInput(InputEvent e)
    {
        if (e is InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.Left })
        {
            GrabFocus();
            // Like a stock edit box: a click selects the whole number so typing replaces it (the hire count
            // was otherwise appended to the current maximum and clamped to the wrong quantity).
            _caret = _value.Length;
            _selectAll = _value.Length > 0;
            _blink = 0;
            QueueRedraw();
            AcceptEvent();
            return;
        }
        if (e is not InputEventKey { Pressed: true } k || !HasFocus()) return;
        _caret = Math.Clamp(_caret, 0, _value.Length);
        switch (k.Keycode)
        {
            case Key.Backspace:
                if (_selectAll) SetTextValue("");
                else if (_caret > 0) SetTextValue(_value.Remove(_caret - 1, 1), _caret - 1);
                break;
            case Key.Delete:
                if (_selectAll) SetTextValue("");
                else if (_caret < _value.Length) SetTextValue(_value.Remove(_caret, 1), _caret);
                break;
            case Key.Left:
                _selectAll = false; if (_caret > 0) _caret--; break;
            case Key.Right:
                _selectAll = false; if (_caret < _value.Length) _caret++; break;
            case Key.Home:
                _selectAll = false; _caret = 0; break;
            case Key.End:
                _selectAll = false; _caret = _value.Length; break;
            case Key.Enter or Key.KpEnter:
                Submitted?.Invoke(_value);
                RunSequence(Window.OnReturn);
                break;
            case Key.Escape:
                RunSequence(Window.OnEscape);
                ReleaseFocus();
                break;
            default:
                char ch = (char)k.Unicode;
                if (ch < 32 || (Numeric && !char.IsDigit(ch))) return;
                if (_selectAll) { SetTextValue(ch.ToString()); }
                else if (_value.Length < MaxLength)
                {
                    var v = _value.Insert(_caret, ch.ToString());
                    SetTextValue(v, _caret + 1);
                }
                else return;
                break;
        }
        _blink = 0;
        AcceptEvent();
    }

    void SetTextValue(string next, int? caret = null)
    {
        _value = next;
        _caret = caret ?? next.Length;
        _selectAll = false;
        Changed?.Invoke(_value);
        QueueRedraw();
    }
}
