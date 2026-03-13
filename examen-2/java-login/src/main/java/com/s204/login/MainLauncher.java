package com.s204.login;

import com.s204.login.bridge.PythonBridge;
import com.s204.login.ui.Pc1RegistroFrame;
import com.s204.login.ui.Pc2LoginFrame;
import com.s204.login.ui.Theme;

import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.SwingUtilities;
import java.awt.BorderLayout;
import java.awt.GridLayout;

public class MainLauncher {

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            PythonBridge bridge = new PythonBridge();

            JFrame frame = new JFrame("Login Facial Java");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setSize(420, 220);
            frame.setLocationRelativeTo(null);

            JPanel p = new JPanel(new BorderLayout(8, 8));
            Theme.styleRootPanel(p);
            JLabel title = new JLabel("Selecciona modulo", JLabel.CENTER);
            Theme.styleLabel(title);
            p.add(title, BorderLayout.NORTH);

            JPanel center = new JPanel(new GridLayout(2, 1, 8, 8));
            center.setBackground(Theme.BG_MAIN);
            JButton btnPc1 = new JButton("PC1 Registro");
            JButton btnPc2 = new JButton("PC2 Login");
            Theme.styleButton(btnPc1, Theme.ACCENT_BLUE);
            Theme.styleButton(btnPc2, Theme.ACCENT_GREEN);

            btnPc1.addActionListener(_e -> new Pc1RegistroFrame(bridge).setVisible(true));
            btnPc2.addActionListener(_e -> new Pc2LoginFrame(bridge).setVisible(true));

            center.add(btnPc1);
            center.add(btnPc2);
            p.add(center, BorderLayout.CENTER);

            frame.setContentPane(p);
            frame.setVisible(true);
        });
    }
}
