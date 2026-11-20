package com.awd.job.health;

import org.springframework.boot.actuate.health.Health;
import org.springframework.boot.actuate.health.HealthIndicator;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Component;

/**
 * Health check métier : vérifie qu'une requête SQL simple peut être exécutée.
 * L'indicateur db natif d'Actuator reste également actif.
 */
@Component("jobDatabase")
public class JobDatabaseHealthIndicator implements HealthIndicator {

    private final JdbcTemplate jdbcTemplate;

    public JobDatabaseHealthIndicator(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Health health() {
        try {
            Integer result = jdbcTemplate.queryForObject("SELECT 1", Integer.class);
            if (Integer.valueOf(1).equals(result)) {
                return Health.up()
                        .withDetail("database", "MySQL")
                        .withDetail("check", "SELECT 1")
                        .build();
            }
            return Health.down()
                    .withDetail("database", "MySQL")
                    .withDetail("reason", "Unexpected result returned by SELECT 1")
                    .build();
        } catch (DataAccessException exception) {
            return Health.down(exception)
                    .withDetail("database", "MySQL")
                    .build();
        }
    }
}
