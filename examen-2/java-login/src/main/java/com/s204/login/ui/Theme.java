package com.s204.login.ui;

import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JTextField;
import javax.swing.border.TitledBorder;
import java.awt.Color;
import java.awt.Font;

public final class Theme {

    public static final Color BG_MAIN = new Color(18, 23, 34);
    public static final Color BG_PANEL = new Color(31, 39, 56);
    public static final Color BG_INPUT = new Color(19, 25, 37);

    public static final Color FG_PRIMARY = new Color(236, 242, 255);
    public static final Color FG_SECONDARY = new Color(175, 188, 214);

    public static final Color ACCENT_BLUE = new Color(76, 163, 255);
    public static final Color ACCENT_GREEN = new Color(67, 181, 129);
    public static final Color ACCENT_ORANGE = new Color(238, 168, 72);
    public static final Color ACCENT_RED = new Color(220, 89, 89);

    private Theme() {
    }

    public static void styleRootPanel(JPanel panel) {
        panel.setBackground(BG_MAIN);
    }

    public static void stylePanel(JPanel panel) {
        panel.setBackground(BG_PANEL);
        panel.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(new Color(60, 74, 102), 1),
                BorderFactory.createEmptyBorder(10, 10, 10, 10)
        ));
    }

    public static void styleTitleBorder(JPanel panel, String title) {
        TitledBorder tb = BorderFactory.createTitledBorder(
                BorderFactory.createLineBorder(new Color(76, 97, 130), 1),
                title
        );
        tb.setTitleColor(FG_PRIMARY);
        tb.setTitleFont(new Font("Segoe UI", Font.BOLD, 12));
        panel.setBorder(tb);
    }

    public static JLabel label(String text) {
        JLabel lbl = new JLabel(text);
        lbl.setForeground(FG_PRIMARY);
        return lbl;
    }

    public static void styleLabel(JLabel label) {
        label.setForeground(FG_PRIMARY);
    }

    public static void styleMutedLabel(JLabel label) {
        label.setForeground(FG_SECONDARY);
    }

    public static void styleInput(JTextField input) {
        input.setBackground(BG_INPUT);
        input.setForeground(FG_PRIMARY);
        input.setCaretColor(FG_PRIMARY);
        input.setBorder(BorderFactory.createCompoundBorder(
                BorderFactory.createLineBorder(new Color(83, 102, 136), 1),
                BorderFactory.createEmptyBorder(6, 8, 6, 8)
        ));
    }

    public static void styleButton(JButton button, Color bg) {
        button.setBackground(bg);
        button.setForeground(FG_PRIMARY);
        button.setFont(new Font("Segoe UI", Font.BOLD, 12));
        button.setFocusPainted(false);
        button.setBorder(BorderFactory.createEmptyBorder(8, 10, 8, 10));
    }

    public static void styleCombo(JComponent combo) {
        combo.setBackground(BG_INPUT);
        combo.setForeground(FG_PRIMARY);
        combo.setFont(new Font("Segoe UI", Font.PLAIN, 12));
        combo.setBorder(BorderFactory.createLineBorder(new Color(83, 102, 136), 1));
    }
}