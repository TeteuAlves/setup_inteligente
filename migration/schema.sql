-- ============================================================
--  JBT MARAEL – SETUP INTELIGENTE v2.0
--  Schema completo do banco de dados
-- ============================================================

CREATE DATABASE IF NOT EXISTS `setup_jbt`
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE `setup_jbt`;

-- ============================================================
--  EQUIPE DO SETUP (fixo, sem login)
-- ============================================================
CREATE TABLE IF NOT EXISTS `equipe` (
    `id`        INT AUTO_INCREMENT PRIMARY KEY,
    `nome`      VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT IGNORE INTO `equipe` (`nome`) VALUES
    ('Vanderlei'), ('Pedro'), ('Matheus'), ('Eduardo'), ('Miguel');

-- ============================================================
--  ARMÁRIOS (cadastro dinâmico pelo usuário)
-- ============================================================
CREATE TABLE IF NOT EXISTS `armarios` (
    `id`        INT AUTO_INCREMENT PRIMARY KEY,
    `codigo`    VARCHAR(50)  NOT NULL UNIQUE,
    `descricao` VARCHAR(200),
    `criado_em` DATETIME     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  ESPAÇOS dentro do armário (prateleiras, gavetas, etc.)
-- ============================================================
CREATE TABLE IF NOT EXISTS `espacos` (
    `id`         INT AUTO_INCREMENT PRIMARY KEY,
    `armario_id` INT          NOT NULL,
    `codigo`     VARCHAR(50)  NOT NULL,
    `descricao`  VARCHAR(200),
    CONSTRAINT `fk_espaco_armario`
        FOREIGN KEY (`armario_id`) REFERENCES `armarios`(`id`)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  FERRAMENTAS (brocas, machos, fresas, etc.) — sem localização
-- ============================================================
CREATE TABLE IF NOT EXISTS `ferramentas` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `nome`           VARCHAR(150) NOT NULL,
    `tipo`           VARCHAR(80)  NOT NULL,
    `codigo`         VARCHAR(80)  UNIQUE NOT NULL,
    `descricao`      TEXT,
    `unidade`        VARCHAR(10)  DEFAULT 'un',
    `estoque_minimo` INT          DEFAULT 2,
    `quantidade`     INT          DEFAULT 0,
    `criado_em`      DATETIME     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  SÚBITOS (dispositivos simples com quantidade)
-- ============================================================
CREATE TABLE IF NOT EXISTS `subitos` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `nome`           VARCHAR(150) NOT NULL,
    `codigo`         VARCHAR(80)  UNIQUE NOT NULL,
    `descricao`      TEXT,
    `estoque_minimo` INT          DEFAULT 1,
    `quantidade`     INT          DEFAULT 0,
    `criado_em`      DATETIME     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  DISPOSITIVOS (com localização em armário/espaço)
-- ============================================================
CREATE TABLE IF NOT EXISTS `dispositivos` (
    `id`         INT AUTO_INCREMENT PRIMARY KEY,
    `codigo`     VARCHAR(80)  UNIQUE NOT NULL,
    `nome`       VARCHAR(150) NOT NULL,
    `descricao`  TEXT,
    `armario_id` INT,
    `espaco_id`  INT,
    `status`     ENUM('disponivel','emprestado') DEFAULT 'disponivel',
    `criado_em`  DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_disp_armario`
        FOREIGN KEY (`armario_id`) REFERENCES `armarios`(`id`)
        ON DELETE SET NULL ON UPDATE CASCADE,
    CONSTRAINT `fk_disp_espaco`
        FOREIGN KEY (`espaco_id`) REFERENCES `espacos`(`id`)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  MATERIAIS (flap, disco de corte, etc.)
-- ============================================================
CREATE TABLE IF NOT EXISTS `materiais` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `nome`           VARCHAR(150) NOT NULL,
    `codigo`         VARCHAR(80)  UNIQUE NOT NULL,
    `descricao`      TEXT,
    `unidade`        VARCHAR(20)  DEFAULT 'un',
    `estoque_minimo` INT          DEFAULT 5,
    `quantidade`     INT          DEFAULT 0,
    `criado_em`      DATETIME     DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  DISTRIBUIÇÕES (movimentações unificadas)
-- ============================================================
CREATE TABLE IF NOT EXISTS `distribuicoes` (
    `id`              INT AUTO_INCREMENT PRIMARY KEY,
    `categoria`       ENUM('ferramenta','subito','dispositivo','material') NOT NULL,
    `item_id`         INT          NOT NULL,
    `quantidade`      INT          NOT NULL DEFAULT 1,
    `fornecedor_id`   INT          NOT NULL,   -- quem do setup entregou
    `operador`        VARCHAR(150) NOT NULL,   -- quem pegou (texto livre)
    `observacao`      TEXT,
    `status`          ENUM('aberto','devolvido') DEFAULT 'aberto',
    `data_saida`      DATETIME DEFAULT CURRENT_TIMESTAMP,
    `data_devolucao`  DATETIME,
    CONSTRAINT `fk_dist_fornecedor`
        FOREIGN KEY (`fornecedor_id`) REFERENCES `equipe`(`id`)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  MÁQUINAS
-- ============================================================
CREATE TABLE IF NOT EXISTS `maquinas` (
    `id`        INT AUTO_INCREMENT PRIMARY KEY,
    `codigo`    VARCHAR(80)  UNIQUE NOT NULL,
    `nome`      VARCHAR(150) NOT NULL,
    `descricao` TEXT,
    `criado_em` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  ORDENS DE PRODUÇÃO / PROGRAMAS DE MÁQUINA
-- ============================================================
CREATE TABLE IF NOT EXISTS `ordens_programa` (
    `id`          INT AUTO_INCREMENT PRIMARY KEY,
    `maquina_id`  INT          NOT NULL,
    `numero_op`   VARCHAR(80)  NOT NULL,
    `programa`    VARCHAR(150),
    `responsavel_id` INT,
    `observacao`  TEXT,
    `status`      ENUM('em_andamento','concluido','cancelado') DEFAULT 'em_andamento',
    `criado_em`   DATETIME DEFAULT CURRENT_TIMESTAMP,
    `atualizado_em` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_op_maquina`
        FOREIGN KEY (`maquina_id`) REFERENCES `maquinas`(`id`)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT `fk_op_responsavel`
        FOREIGN KEY (`responsavel_id`) REFERENCES `equipe`(`id`)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  FERRAMENTAS DE CADA OP/PROGRAMA
-- ============================================================
CREATE TABLE IF NOT EXISTS `op_ferramentas` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `ordem_id`       INT          NOT NULL,
    `ferramenta_id`  INT,
    `nome_livre`     VARCHAR(200),   -- caso seja item não cadastrado
    `quantidade`     INT          DEFAULT 1,
    `posicao`        VARCHAR(50),    -- posição no magazine/carrossel (ex: T01)
    `observacao`     TEXT,
    CONSTRAINT `fk_opf_ordem`
        FOREIGN KEY (`ordem_id`) REFERENCES `ordens_programa`(`id`)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT `fk_opf_ferramenta`
        FOREIGN KEY (`ferramenta_id`) REFERENCES `ferramentas`(`id`)
        ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
--  ÍNDICES
-- ============================================================
CREATE INDEX `idx_dist_categoria`   ON `distribuicoes` (`categoria`);
CREATE INDEX `idx_dist_status`      ON `distribuicoes` (`status`);
CREATE INDEX `idx_dist_data`        ON `distribuicoes` (`data_saida`);
CREATE INDEX `idx_op_maquina`       ON `ordens_programa` (`maquina_id`);
CREATE INDEX `idx_opf_ordem`        ON `op_ferramentas` (`ordem_id`);
