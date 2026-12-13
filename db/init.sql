IF DB_ID('telemetry') IS NULL 
    CREATE DATABASE telemetry;
GO

USE telemetry;
GO


IF OBJECT_ID('dbo.machine') IS NULL
CREATE TABLE dbo.machine (
    id INT IDENTITY PRIMARY KEY,
    code NVARCHAR(32) NOT NULL UNIQUE, 
    name NVARCHAR(128) NOT NULL,
    is_active BIT DEFAULT 1
);
GO


IF OBJECT_ID('dbo.telemetry') IS NULL
CREATE TABLE dbo.telemetry (
    id BIGINT IDENTITY PRIMARY KEY,
    machine_id INT NOT NULL FOREIGN KEY REFERENCES dbo.machine(id),
    value FLOAT NOT NULL,              
    ts DATETIME2 NOT NULL              
);
GO


IF OBJECT_ID('dbo.anomaly') IS NULL
CREATE TABLE dbo.anomaly (
    id BIGINT IDENTITY PRIMARY KEY,
    anomaly_id NVARCHAR(36) NOT NULL UNIQUE, 
    machine_id INT NOT NULL FOREIGN KEY REFERENCES dbo.machine(id),
    ts DATETIME2 NOT NULL,
    type NVARCHAR(50) NOT NULL,        
    value FLOAT NOT NULL,
    threshold FLOAT NOT NULL,
    severity NVARCHAR(20) NOT NULL,    
    rule_name NVARCHAR(100) NOT NULL,       
    status NVARCHAR(20) DEFAULT 'New'  
);
GO


IF OBJECT_ID('dbo.rejected') IS NULL
CREATE TABLE dbo.rejected (
    id BIGINT IDENTITY PRIMARY KEY,
    machine_code NVARCHAR(32) NOT NULL,
    raw_value NVARCHAR(50),
    ts DATETIME2 NOT NULL,
    reason NVARCHAR(255) NOT NULL      
);
GO


IF NOT EXISTS (SELECT 1 FROM dbo.machine)
BEGIN
    INSERT INTO dbo.machine (code, name) VALUES 
    (N'M-001', N'Токарный станок №1'),
    (N'M-002', N'Фрезерный станок №2');
END
GO